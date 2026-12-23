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
    let stream = impl_op_extension(&input).unwrap_or_else(syn::Error::into_compile_error);
    proc_macro::TokenStream::from(stream)
}

struct Op<'syn> {
    ident: &'syn syn::Ident,
    attrs: &'syn Vec<syn::Attribute>,
    sig_expr: &'syn syn::Expr,
}

fn impl_op_extension(ast: &syn::ExprMatch) -> syn::Result<proc_macro2::TokenStream> {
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
        }

        impl HasConcrete for #op_def_ident {
            type Concrete = #concrete_op_ident;

            fn instantiate(&self, args: &[TypeArg]) -> Result<Self::Concrete, OpLoadError> {
                if !args.is_empty() {
                    return Err(SignatureError::InvalidTypeArgs.into());
                }
                Ok(Self::Concrete { def: *self })
            }
        }

        impl HasDef for #concrete_op_ident {
            type Def = #op_def_ident;
        }

        impl MakeExtensionOp for #concrete_op_ident {
            fn op_id(&self) -> OpName {
                self.def.opdef_id()
            }

            fn from_extension_op(ext_op: &ExtensionOp) -> Result<Self, OpLoadError> {
                let def = #op_def_ident::from_def(ext_op.def())?;
                def.instantiate(ext_op.args())
            }

            fn type_args(&self) -> Vec<TypeArg> {
                vec![]
            }
        }

        impl MakeRegisteredOp for #concrete_op_ident {
            fn extension_id(&self) -> ExtensionId {
                EXTENSION_ID.clone()
            }

            fn extension_ref(&self) -> Arc<Extension> {
                EXTENSION.clone()
            }
        }


        impl MakeOpDef for #op_def_ident {
            fn opdef_id(&self) -> OpName {
                <&Self as Into<&'static str>>::into(self).into()
            }

            fn from_def(op_def: &OpDef) -> Result<Self, OpLoadError> {
                try_from_name(op_def.name(), op_def.extension_id())
            }

            fn extension(&self) -> ExtensionId {
                EXTENSION_ID.clone()
            }

            fn extension_ref(&self) -> Weak<Extension> {
                Arc::downgrade(&EXTENSION)
            }

            fn init_signature(&self, _extension_ref: &Weak<Extension>) -> SignatureFunc {
                use #op_def_ident::*;
                match self {
                    #(#signatures,)*
                }
            }

            fn description(&self) -> String {
                self.get_variant_docs().into()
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
            Clone, Copy, Debug, DocumentedVariants, Hash, PartialEq, Eq, EnumIter, IntoStaticStr, EnumString,
        )]
        #[expect(non_camel_case_types)]
        #[non_exhaustive]
        pub enum #op_def_ident {
            #(#variants)*
        }
    };
    Ok((generated, op_def_ident))
}
