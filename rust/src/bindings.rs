//! Supporting Rust module for the Python bindings.

mod hugr;

use pyo3::pymodule;
/// Python module containing the Rust bindings.
///
/// The definitions here should be reflected in the `src/guppyft/_bindings/__init__.pyi` type stubs.
#[pymodule]
mod _bindings {
    #[pymodule_export]
    use super::hugr::RsHugr;
    use crate::{implement_ops, replacement};
    use anyhow::{Context, bail};
    use hugr_core::extension::ExtensionId;
    use hugr_core::hugr::internal::HugrMutInternals;
    use hugr_core::types::{CustomType, Type};
    use itertools::Itertools as _;
    use pyo3::exceptions::PyValueError;
    use pyo3::prelude::*;
    use std::collections::{BTreeMap, HashMap, HashSet};
    use tket::hugr::extension::ExtensionRegistry;
    use tket::hugr::types::TypeArg;
    use tket::hugr::{Hugr, HugrView};
    use tket::passes::ComposablePass;

    /// A single [`hugr::types::TypeArg`] value as passed from Python, either an int
    /// (mapped to a `BoundedNat` argument) or a str (mapped to a `String` argument).
    #[derive(Debug, Clone, FromPyObject)]
    enum PyTypeArgValue {
        Int(u64),
        Str(String),
    }

    impl From<PyTypeArgValue> for TypeArg {
        fn from(value: PyTypeArgValue) -> Self {
            match value {
                PyTypeArgValue::Int(n) => TypeArg::from(n),
                PyTypeArgValue::Str(s) => TypeArg::from(s),
            }
        }
    }

    fn decode_ty_replacements(
        replacements: Option<&RsHugr>,
        program: &mut Hugr,
    ) -> anyhow::Result<HashMap<CustomType, Type>> {
        let mut type_map = HashMap::new();
        let Some(RsHugr { hugr }) = replacements else {
            return Ok(type_map);
        };
        for node in hugr.children(hugr.module_root()) {
            let decl = hugr
                .get_optype(node)
                .as_func_decl()
                .context("Expected a function declaration for each explicit type replacement")?;
            let signature = decl
                .signature()
                .instantiate(&[])
                .context("Invalid type replacement signature")?;
            let ([source], [destination]) = (signature.input.as_ref(), signature.output.as_ref())
            else {
                bail!("Expected one source and one destination per explicit type replacement");
            };
            let Some(source) = source.as_extension() else {
                bail!("Type replacement source must be a concrete extension type, got {source}");
            };
            if type_map
                .insert(source.clone(), destination.clone())
                .is_some()
            {
                bail!("Duplicate explicit type replacement for {source}");
            }
        }
        program.extensions_mut().extend(hugr.extensions().clone());
        Ok(type_map)
    }

    #[pyfunction]
    #[pyo3(signature = (rs_hugr, op_replacements, compound_op_replacements, ty_replacements, extensions=None, *, adapt_rotation_inputs=false, explicit_ty_replacements=None))]
    fn _run_replacement_compiler(
        rs_hugr: &mut RsHugr,
        op_replacements: BTreeMap<(String, String), (String, String, Vec<PyTypeArgValue>)>,
        compound_op_replacements: BTreeMap<(String, String), RsHugr>,
        ty_replacements: BTreeMap<(String, String), (String, String)>,
        extensions: Option<String>,
        adapt_rotation_inputs: bool,
        explicit_ty_replacements: Option<RsHugr>,
    ) -> PyResult<()> {
        let op_replacements = op_replacements
            .into_iter()
            .map(|(key, (tgt_ext, tgt_op, tgt_args))| {
                let tgt_args: Vec<TypeArg> = tgt_args.into_iter().map_into().collect();
                (key, (tgt_ext, tgt_op, tgt_args))
            })
            .collect();

        let compound_op_replacements = compound_op_replacements
            .into_iter()
            .map(|(key, rs_hugr)| (key, rs_hugr.hugr))
            .collect();

        let hugr = &mut rs_hugr.hugr;
        let type_map = decode_ty_replacements(explicit_ty_replacements.as_ref(), hugr)
            .context("decoding explicit type replacements")
            .map_err(|err| PyValueError::new_err(format!("{err:#}")))?;
        let extensions = match extensions {
            Some(json) => Some(
                ExtensionRegistry::load_json(json.as_bytes(), hugr.extensions()).map_err(|e| {
                    PyValueError::new_err(format!("Could not load additional extensions: {e}"))
                })?,
            ),
            None => None,
        };

        let compiler = replacement::ReplacementCompiler::new(
            op_replacements,
            compound_op_replacements,
            ty_replacements,
            type_map,
            extensions,
            adapt_rotation_inputs,
        );
        compiler.run(hugr).map_err(|e| {
            PyValueError::new_err(format!("Error running replacement compiler: {e}"))
        })?;

        Ok(())
    }

    #[pyfunction]
    #[pyo3(signature = (rs_hugr, op_replacements, replaceable_types, check_eliminated, *, adapt_rotation_inputs=false))]
    fn _implement_ops(
        rs_hugr: &mut RsHugr,
        op_replacements: BTreeMap<implement_ops::OpId, (RsHugr, String)>,
        replaceable_types: HashSet<implement_ops::TypeId>,
        check_eliminated: Vec<String>,
        adapt_rotation_inputs: bool,
    ) -> PyResult<()> {
        let hugr = &mut rs_hugr.hugr;

        let new_ops = op_replacements
            .into_iter()
            .map(|(k, (rs_hugr, func_name))| (k, (rs_hugr.hugr, func_name)))
            .collect();

        let ty_hashset = replaceable_types
            .iter()
            .filter_map(|(ext_str, ty_str)| {
                let ext = hugr.extensions().get(ext_str)?;
                let ty = ext.get_type(ty_str).ok_or_else(|| {
                    PyValueError::new_err(format!(
                        "Unknown type in ty_replacements: '{ext_str}.{ty_str}'"
                    ))
                });
                Some(ty.map(|ty| (ty.extension_id().clone(), ty.name().clone())))
            })
            .collect::<PyResult<HashSet<_>>>()?;

        let check_eliminated = check_eliminated
            .into_iter()
            .map(|ext_str| Ok(ExtensionId::new(ext_str)?))
            .collect::<anyhow::Result<_>>()?;

        let pass = implement_ops::ImplementOpsPass::new(
            new_ops,
            ty_hashset,
            check_eliminated,
            adapt_rotation_inputs,
        );
        pass.run(hugr)
            .context("Could not successfully run the implement ops pass")?;

        Ok(())
    }
}
