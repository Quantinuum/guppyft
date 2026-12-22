//! QEC extensions for HUGRs

//! HUGR extensions for logical operations on QEC codes.
pub mod self_dual_k1;

pub mod iceberg;

pub mod steane;

pub mod toy_k2;

pub mod helix;

pub mod std;

#[cfg(feature = "cli")]
pub mod cli;
