use quote::quote;

/// Generate an op extension from a match-like expression:
/// ```
/// /// General doc comment for my extension and other additional attributes
/// match <basic-name> {
///     /// Doc comment for op 1 and other variant attributes
///     op_1 => sig_1,
///     /// Doc comment for op 2 and other variant attributes
///     op_2 => sig_2,
/// }
/// ```
///
/// The resulting `<basic-name>Def` enum contains all of the variants with the respective doc
/// comments, and all required traits to call
/// ```
/// <basic-name>Def::load_all_ops(extension, extension_ref).unwrap();
/// ```
/// when loading the extension for the first time.
///
/// Requires in the calling scope:
/// - A `const EXTENSION_ID: ExtensionId`
/// - A `static Extension: Deref<Arc<Extension>>`. Must be use the `EXTENSION_ID` and must be the
///   same extension that is used to register all of the ops (see above).
#[proc_macro]
pub fn op_extension(input: proc_macro::TokenStream) -> proc_macro::TokenStream {
    let input = syn::parse_macro_input!(input as syn::ExprMatch);
    let stream = impl_op_extension(&input, true).unwrap_or_else(syn::Error::into_compile_error);
    proc_macro::TokenStream::from(stream)
}

#[proc_macro]
pub fn op_extension_no_args(input: proc_macro::TokenStream) -> proc_macro::TokenStream {
    let input = syn::parse_macro_input!(input as syn::ExprMatch);
    let stream = impl_op_extension(&input, false).unwrap_or_else(syn::Error::into_compile_error);
    proc_macro::TokenStream::from(stream)
}

struct Op<'syn> {
    ident: &'syn syn::Ident,
    attrs: &'syn Vec<syn::Attribute>,
    sig_expr: &'syn syn::Expr,
}

fn impl_op_extension(ast: &syn::ExprMatch, args: bool) -> syn::Result<proc_macro2::TokenStream> {
    let ops = ast
        .arms
        .iter()
        .map(|arm| {
            let ident = match &arm.pat {
                syn::Pat::Ident(ident) => &ident.ident,
                _ => {
                    return Err(syn::Error::new_spanned(
                        &arm.pat,
                        "Unknown op def pattern: Can only handle paths as patterns",
                    ));
                }
            };

            Ok(Op {
                ident,
                attrs: &arm.attrs,
                sig_expr: arm.body.as_ref(),
            })
        })
        .collect::<syn::Result<Vec<_>>>()?;

    let extension_name = &ast.expr;
    let (op_def, op_def_ident) = generate_op_def(ast, &ops)?;
    let concrete_op_doc = format!("Concrete operation for `{}`", op_def_ident);
    let concrete_op_ident = syn::Ident::new(
        &format!("Concrete{}", quote!(#extension_name)),
        syn::spanned::Spanned::span(&ast.expr),
    );
    let concrete_op_args_def = if args {
        quote!(
            /// Complete type arguments in the order expected by the operation definition.
            pub args: Vec<TypeArg>,
        )
    } else {
        quote!()
    };
    let instantiate_impl = if args {
        quote!(
            fn instantiate(
                &self,
                type_args: &[TypeArg],
            ) -> Result<Self::Concrete, hugr::extension::simple_op::OpLoadError> {
                Ok(Self::Concrete {
                    def: *self,
                    args: type_args.to_vec(),
                })
            }
        )
    } else {
        quote!(
            fn instantiate(
                &self,
                type_args: &[TypeArg],
            ) -> Result<Self::Concrete, hugr::extension::simple_op::OpLoadError> {
                if !type_args.is_empty() {
                    return Err(hugr::extension::SignatureError::InvalidTypeArgs.into());
                }
                Ok(Self::Concrete { def: *self })
            }
        )
    };
    let make_ext_op_type_args_impl = if args {
        quote!(self.args.clone())
    } else {
        quote!(vec![])
    };

    let signatures = ops
        .iter()
        .map(|op| {
            let ident = op.ident;
            let sig_expr = op.sig_expr;
            quote! {
                #ident => #sig_expr
            }
        })
        .collect::<Vec<_>>();

    let generated = quote! {
        #op_def

        #[doc = #concrete_op_doc]
        pub struct #concrete_op_ident {
            /// The kind of operation.
            pub def: #op_def_ident,
            #concrete_op_args_def
        }

        impl hugr::extension::simple_op::HasConcrete for #op_def_ident {
            type Concrete = #concrete_op_ident;

            #instantiate_impl
        }

        impl hugr::extension::simple_op::HasDef for #concrete_op_ident {
            type Def = #op_def_ident;
        }

        impl hugr::extension::simple_op::MakeExtensionOp for #concrete_op_ident {
            fn op_id(&self) -> hugr::ops::OpName {
                self.def.opdef_id()
            }

            fn from_extension_op(ext_op: &hugr::ops::ExtensionOp) -> Result<Self, hugr::extension::simple_op::OpLoadError> {
                let def = #op_def_ident::from_def(ext_op.def())?;
                hugr::extension::simple_op::HasConcrete::instantiate(&def, ext_op.args())
            }

            fn type_args(&self) -> Vec<TypeArg> {
                #make_ext_op_type_args_impl
            }
        }

        impl hugr::extension::simple_op::MakeRegisteredOp for #concrete_op_ident {
            fn extension_id(&self) -> hugr::extension::ExtensionId {
                EXTENSION_ID.clone()
            }

            fn extension_ref(&self) -> std::sync::Arc<hugr::Extension> {
                EXTENSION.clone()
            }
        }


        impl hugr::extension::simple_op::MakeOpDef for #op_def_ident {
            fn opdef_id(&self) -> hugr::ops::OpName {
                <&Self as Into<&'static str>>::into(self).into()
            }

            fn from_def(op_def: &hugr::extension::OpDef) -> Result<Self, hugr::extension::simple_op::OpLoadError> {
                hugr::extension::simple_op::try_from_name(op_def.name(), op_def.extension_id())
            }

            fn extension(&self) -> hugr::extension::ExtensionId {
                EXTENSION_ID.clone()
            }

            fn extension_ref(&self) -> std::sync::Weak<hugr::Extension> {
                std::sync::Arc::downgrade(&EXTENSION)
            }

            fn init_signature(&self, _extension_ref: &std::sync::Weak<hugr::Extension>) -> hugr::extension::SignatureFunc {
                use #op_def_ident::*;
                match self {
                    #(#signatures,)*
                }
            }

            fn description(&self) -> String {
                documented::DocumentedVariants::get_variant_docs(self).into()
            }
        }
    };
    Ok(generated)
}

fn generate_op_def(
    ast: &syn::ExprMatch,
    ops: &[Op],
) -> syn::Result<(proc_macro2::TokenStream, syn::Ident)> {
    let attrs = &ast.attrs;
    let extension_name = &ast.expr;
    let op_def_ident = syn::Ident::new(
        &format!("{}Def", quote!(#extension_name)),
        syn::spanned::Spanned::span(&ast.expr),
    );

    let variants = ops
        .iter()
        .map(|op| {
            let ident = op.ident;
            let attrs = op.attrs;
            quote! {
                #(#attrs)*
                #ident,
            }
        })
        .collect::<Vec<_>>();

    let generated = quote! {
        #(#attrs)*
        #[derive(
            Clone, Copy, Debug, documented::DocumentedVariants, Hash, PartialEq, Eq, strum::EnumIter, strum::IntoStaticStr, strum::EnumString,
        )]
        #[expect(non_camel_case_types)]
        #[non_exhaustive]
        pub enum #op_def_ident {
            #(#variants)*
        }
    };
    Ok((generated, op_def_ident))
}
