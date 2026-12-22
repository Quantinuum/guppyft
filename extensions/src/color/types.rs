//! Logical block type for color codes.

use std::sync::{Arc, LazyLock};

use hugr::{
    Extension,
    extension::ExtensionId,
    types::{CustomType, Type, TypeArg, TypeBound, TypeName, type_param::TypeParam},
};

/// The extension identifier.
pub const EXTENSION_ID: ExtensionId = ExtensionId::new_unchecked("guppyft.color.types");
/// Extension version.
pub const VERSION: semver::Version = semver::Version::new(0, 0, 1);
/// Type name for a logical color code block.
pub const BLOCK_TYPENAME: TypeName = TypeName::new_inline("block");

/// Type of a block encoding one logical qubit in `n` physical qubits with a distance `d`.
pub fn block_type(n: impl Into<TypeArg>, d: impl Into<TypeArg>) -> Type {
    CustomType::new(
        BLOCK_TYPENAME,
        [n.into(), d.into()],
        EXTENSION_ID,
        VERSION,
        TypeBound::Linear,
        &Arc::downgrade(&EXTENSION),
    )
    .into()
}

/// Extension for logical color code types.
pub static EXTENSION: LazyLock<Arc<Extension>> = LazyLock::new(|| {
    Extension::new_arc(EXTENSION_ID, VERSION, |extension, extension_ref| {
        extension
            .add_type(
                BLOCK_TYPENAME,
                vec![TypeParam::max_nat_kind(); 2],
                "A [[n, 1, d]] color code block with n physical qubits and distance d.".to_owned(),
                TypeBound::Linear.into(),
                extension_ref,
            )
            .unwrap();
    })
});

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_color_types_extension() {
        assert_eq!(EXTENSION.name() as &str, "guppyft.color.types");
        assert_eq!(EXTENSION.types().count(), 1);
        assert_eq!(EXTENSION.operations().count(), 0);
    }
}
