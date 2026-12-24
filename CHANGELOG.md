# Changelog

## [0.8.0](https://github.com/Quantinuum/guppyft/compare/v0.7.2...v0.8.0) (2026-12-24)


### ⚠ BREAKING CHANGES

* Generalise state factory over block type ([#618](https://github.com/Quantinuum/guppyft/issues/618))

### Features

* Explicit type replacements argument for `ReplacementCompiler` ([#621](https://github.com/Quantinuum/guppyft/issues/621)) ([abddb6b](https://github.com/Quantinuum/guppyft/commit/abddb6bdf795664cdcd4f1a9729024dc7dc3dd1a))
* Self-Dual CSS `[[n, 1, d]]` code extension ([#620](https://github.com/Quantinuum/guppyft/issues/620)) ([eb3a102](https://github.com/Quantinuum/guppyft/commit/eb3a102037c1615df2104a73735eeada8d2870b5))


### Documentation

* Convert example notebooks to marimo ([#548](https://github.com/Quantinuum/guppyft/issues/548)) ([02d1684](https://github.com/Quantinuum/guppyft/commit/02d168403cece5698f0f65d17bfbd5f111084bda))
* Fix use of comprises ([#604](https://github.com/Quantinuum/guppyft/issues/604)) ([1f574d2](https://github.com/Quantinuum/guppyft/commit/1f574d2d8a08bdf5e86d2702115150d4513d72af))
* Only show modules title when modules are defined ([#619](https://github.com/Quantinuum/guppyft/issues/619)) ([89bc631](https://github.com/Quantinuum/guppyft/commit/89bc6311e0bf8c9e2a70d2467359c41ae9868c71))
* Update 26.2 release note in Iceberg example ([#605](https://github.com/Quantinuum/guppyft/issues/605)) ([e2fe650](https://github.com/Quantinuum/guppyft/commit/e2fe650f0530f6e7bf2b1e59227cf0f67edc5dc1))


### Code Refactoring

* Generalise state factory over block type ([#618](https://github.com/Quantinuum/guppyft/issues/618)) ([5b6d8b1](https://github.com/Quantinuum/guppyft/commit/5b6d8b1cebe3392f6a75cde8fa6e48bbd3db1b36))

## [0.7.2](https://github.com/Quantinuum/guppyft/compare/v0.7.1...v0.7.2) (2026-12-04)


### Features

* Add `measure_one_z` Iceberg operation  ([#598](https://github.com/Quantinuum/guppyft/issues/598)) ([1a6e072](https://github.com/Quantinuum/guppyft/commit/1a6e07214aee661e4890f5212715c1dbc3fd2e6e))
* Add Iceberg `measure_z_dynq` operation and binding ([#592](https://github.com/Quantinuum/guppyft/issues/592)) ([9794f48](https://github.com/Quantinuum/guppyft/commit/9794f489386bee6e75f1116d2d7b61bffe1da135))
* Export opentelemetry traces for encode pipeline ([#581](https://github.com/Quantinuum/guppyft/issues/581)) ([a912b5e](https://github.com/Quantinuum/guppyft/commit/a912b5e41a25f095d5eea03a7ee228811379416c))


### Documentation

* Add disclaimers about encoding cost and expected error suppression ([#601](https://github.com/Quantinuum/guppyft/issues/601)) ([b380ba7](https://github.com/Quantinuum/guppyft/commit/b380ba7d00c779feb7f2dceb37122e58af5d90fb))
* Add discussion on discard rate trade-off to Iceberg notebook ([#602](https://github.com/Quantinuum/guppyft/issues/602)) ([30ca380](https://github.com/Quantinuum/guppyft/commit/30ca3808c0659fd96fcdb71ce1e1ab6ba6c3a3b6))
* Enable automatic API types from Python annotations ([#586](https://github.com/Quantinuum/guppyft/issues/586)) ([00438d1](https://github.com/Quantinuum/guppyft/commit/00438d16718e1d270df12a69d0c27618e58fbfb1))
* Export submodules by hand instead of relying on __all__ contents ([#585](https://github.com/Quantinuum/guppyft/issues/585)) ([fd5cf6b](https://github.com/Quantinuum/guppyft/commit/fd5cf6b9bf7f89cbf40cb5ab851aca2188e19a2c))
* Hide plotting code in Iceberg encoding example ([#600](https://github.com/Quantinuum/guppyft/issues/600)) ([d1cd8dc](https://github.com/Quantinuum/guppyft/commit/d1cd8dc530780b436fe4139f5827288c88447cac))

## [0.7.1](https://github.com/Quantinuum/guppyft/compare/v0.7.0...v0.7.1) (2026-11-27)


### Features

* Add CudaQ decoder Guppy interface ([#563](https://github.com/Quantinuum/guppyft/issues/563)) ([4f7c288](https://github.com/Quantinuum/guppyft/commit/4f7c28807b4dac0d8cde5cd5bf264865b12fbdc3))
* Add new constructor to state factory ([#575](https://github.com/Quantinuum/guppyft/issues/575)) ([ae1e538](https://github.com/Quantinuum/guppyft/commit/ae1e53860f7dbda47a4c087e92d5ce3c64cd27e9))


### Bug Fixes

* Compile single op replacement functions before fetching their link name ([#579](https://github.com/Quantinuum/guppyft/issues/579)) ([60ff05c](https://github.com/Quantinuum/guppyft/commit/60ff05c1579bc9e616c1a8bf19616bbb557b1bdb))


### Documentation

* Clean up Iceberg API docs ([#574](https://github.com/Quantinuum/guppyft/issues/574)) ([b350d0e](https://github.com/Quantinuum/guppyft/commit/b350d0e0f23724db7d36ca110dc4b2f6f4456097))
* Exclude some automatically derived dunder methods from the docs ([#572](https://github.com/Quantinuum/guppyft/issues/572)) ([d8fa6ed](https://github.com/Quantinuum/guppyft/commit/d8fa6edc138599184189afe28351851139918a0a))
* Fix incomplete intro paragraph in verifier notebook ([#583](https://github.com/Quantinuum/guppyft/issues/583)) ([fb0fc35](https://github.com/Quantinuum/guppyft/commit/fb0fc35398780c684068229baec6f6f2edf4ca2f))
* Iceberg autoencoding example ([#547](https://github.com/Quantinuum/guppyft/issues/547)) ([de34b0b](https://github.com/Quantinuum/guppyft/commit/de34b0b5f7388d8f9b3e582c7a3b0d4cdde3327f))
* Rename Iceberg block size variable from `N` to `k` ([#570](https://github.com/Quantinuum/guppyft/issues/570)) ([f440a7c](https://github.com/Quantinuum/guppyft/commit/f440a7c7d4a1c3b41c720b4bb16a014ba9498858))

## [0.7.0](https://github.com/Quantinuum/guppyft/compare/v0.6.3...v0.7.0) (2026-11-23)


### ⚠ BREAKING CHANGES

* Require configuration of the QED policy in the Iceberg builder ([#551](https://github.com/Quantinuum/guppyft/issues/551))
* Require all builder options to be set prior to building instances ([#564](https://github.com/Quantinuum/guppyft/issues/564))
* Require generating declarations from ops explicitly ([#560](https://github.com/Quantinuum/guppyft/issues/560))

### Features

* Accept libraries for op implementation serialised as bytes ([#561](https://github.com/Quantinuum/guppyft/issues/561)) ([03222f3](https://github.com/Quantinuum/guppyft/commit/03222f3e00c0d75a863dab424635a132a891140a))


### Code Refactoring

* Require all builder options to be set prior to building instances ([#564](https://github.com/Quantinuum/guppyft/issues/564)) ([a1bbabe](https://github.com/Quantinuum/guppyft/commit/a1bbabedda6087e2362576f3564fdb1c967e3da0))
* Require configuration of the QED policy in the Iceberg builder ([#551](https://github.com/Quantinuum/guppyft/issues/551)) ([9bf187b](https://github.com/Quantinuum/guppyft/commit/9bf187b03212d1972e7827a549287518d20fb07b))
* Require generating declarations from ops explicitly ([#560](https://github.com/Quantinuum/guppyft/issues/560)) ([60036aa](https://github.com/Quantinuum/guppyft/commit/60036aaf66387b6f607322fde1cdaf59a06dc35a))

## [0.6.3](https://github.com/Quantinuum/guppyft/compare/v0.6.2...v0.6.3) (2026-11-16)


### Features

* Dynamically change `StateFactory` size based on available blocks ([#533](https://github.com/Quantinuum/guppyft/issues/533)) ([15ee3bb](https://github.com/Quantinuum/guppyft/commit/15ee3bb3df94f8c2fb2ebc82d6178ec0123c50a1))
* Insert `to_halfturns` ops for rotation types in `implement_ops` pass ([#510](https://github.com/Quantinuum/guppyft/issues/510)) ([aa804d3](https://github.com/Quantinuum/guppyft/commit/aa804d3a410a8f2468bad7f1d124c31cbed2e161))


### Performance Improvements

* Cache extensions loaded from json ([#543](https://github.com/Quantinuum/guppyft/issues/543)) ([dfb95d4](https://github.com/Quantinuum/guppyft/commit/dfb95d4b443e1c677d1fbfc539a255327178863d))

## [0.6.2](https://github.com/Quantinuum/guppyft/compare/v0.6.1...v0.6.2) (2026-11-11)


### Bug Fixes

* Include extensions when serialising hugrs for op implementation ([#536](https://github.com/Quantinuum/guppyft/issues/536)) ([cdbbb1d](https://github.com/Quantinuum/guppyft/commit/cdbbb1d9c630fcd4e3a51932ccb47be285c77278))

## [0.6.1](https://github.com/Quantinuum/guppyft/compare/v0.6.0...v0.6.1) (2026-11-06)


### Features

* Add `implement_ops` and `encode` pass to the `toy_k2` architecture ([#407](https://github.com/Quantinuum/guppyft/issues/407)) ([83abe1f](https://github.com/Quantinuum/guppyft/commit/83abe1f323065d75e558519c033afd7e89a6509e))
* Add HUGR extension for `toy_k2` architecture ([#321](https://github.com/Quantinuum/guppyft/issues/321)) ([cc0466f](https://github.com/Quantinuum/guppyft/commit/cc0466f963fcf703e977ab4bce84dbf47c7167d1))
* Add logical Guppy bindings to the `toy_k2` architecture ([#326](https://github.com/Quantinuum/guppyft/issues/326)) ([002b1f8](https://github.com/Quantinuum/guppyft/commit/002b1f82554bee728e3aa5e8775ce3eb0b8cd054))
* Add primitives for the `toy_k2` architecture ([#315](https://github.com/Quantinuum/guppyft/issues/315)) ([b679062](https://github.com/Quantinuum/guppyft/commit/b6790627ad5b770f816e809b39544c4f5350bf37))
* Deserialisation for Iceberg and Steane builders ([#522](https://github.com/Quantinuum/guppyft/issues/522)) ([f6605af](https://github.com/Quantinuum/guppyft/commit/f6605af35e3e449250d9776888735f2f86081146))

## [0.6.0](https://github.com/Quantinuum/guppyft/compare/v0.5.1...v0.6.0) (2026-11-04)


### ⚠ BREAKING CHANGES

* Configure full RUS state factory in Iceberg builder ([#520](https://github.com/Quantinuum/guppyft/issues/520))
* Remove init style configuration from Iceberg ([#519](https://github.com/Quantinuum/guppyft/issues/519))
* Rename Iceberg ops and bindings for consistency ([#518](https://github.com/Quantinuum/guppyft/issues/518))
* Modify Iceberg borrow/restore pattern, with ops for taking and putting only single dynamic qubits ([#509](https://github.com/Quantinuum/guppyft/issues/509))

### Features

* Add Iceberg architecture builder and annotation ([#517](https://github.com/Quantinuum/guppyft/issues/517)) ([aa732b7](https://github.com/Quantinuum/guppyft/commit/aa732b79d6ae2a76bbc1b3a349228a251c9379e5))
* Configure full RUS state factory in Iceberg builder ([#520](https://github.com/Quantinuum/guppyft/issues/520)) ([ea6b73a](https://github.com/Quantinuum/guppyft/commit/ea6b73ae7ba995b1c1782e69f2ed1adfec81fb92))


### Documentation

* Rename Nexus Cloud to Nexus Console ([#515](https://github.com/Quantinuum/guppyft/issues/515)) ([985e82d](https://github.com/Quantinuum/guppyft/commit/985e82d187c7bcde287b21aad3cf7a789765f2d4))


### Code Refactoring

* Modify Iceberg borrow/restore pattern, with ops for taking and putting only single dynamic qubits ([#509](https://github.com/Quantinuum/guppyft/issues/509)) ([68d0887](https://github.com/Quantinuum/guppyft/commit/68d0887933edf977e07be41c84b6cc110e5d9bfd))
* Remove init style configuration from Iceberg ([#519](https://github.com/Quantinuum/guppyft/issues/519)) ([e1fb331](https://github.com/Quantinuum/guppyft/commit/e1fb33110a91492816212af8020bce00059c5f73))
* Rename Iceberg ops and bindings for consistency ([#518](https://github.com/Quantinuum/guppyft/issues/518)) ([3692b7f](https://github.com/Quantinuum/guppyft/commit/3692b7f049cf5759e34d188046dfe1bbe7a2b028))

## [0.5.1](https://github.com/Quantinuum/guppyft/compare/v0.5.0...v0.5.1) (2026-10-28)


### Documentation

* Clean split between encoding layers and milestones in architecture dev guide ([#496](https://github.com/Quantinuum/guppyft/issues/496)) ([9bb16c2](https://github.com/Quantinuum/guppyft/commit/9bb16c2099b31e5b1fdc012f5d0e5bef48d06373))

## [0.5.0](https://github.com/Quantinuum/guppyft/compare/v0.4.0...v0.5.0) (2026-10-27)


### ⚠ BREAKING CHANGES

* Remove `ry` and `ry_dynq` Iceberg operations ([#501](https://github.com/Quantinuum/guppyft/issues/501))
* Update names and documentation for Iceberg rotation ops ([#498](https://github.com/Quantinuum/guppyft/issues/498))

### Features

* Add `QECStyle.Reichardt` to the Steane architecture ([#491](https://github.com/Quantinuum/guppyft/issues/491)) ([62d51ba](https://github.com/Quantinuum/guppyft/commit/62d51ba4d4f2d30df27ce2566406a7f2fa7e8acc))
* Add Helix extension with Python and Guppy bindings ([#478](https://github.com/Quantinuum/guppyft/issues/478)) ([8207abc](https://github.com/Quantinuum/guppyft/commit/8207abcd85991a7be34659ed92d55943b8f7770f))
* Add mixed Pauli exponentials operations to Iceberg ([#503](https://github.com/Quantinuum/guppyft/issues/503)) ([4677899](https://github.com/Quantinuum/guppyft/commit/4677899a45345795f4e80319effa71b32cdf9e1c))


### Bug Fixes

* Do not modify input package in place during encoding ([#490](https://github.com/Quantinuum/guppyft/issues/490)) ([b3e2596](https://github.com/Quantinuum/guppyft/commit/b3e2596c9769c24079b4226af97b31d0e3f01497))


### Code Refactoring

* Remove `ry` and `ry_dynq` Iceberg operations ([#501](https://github.com/Quantinuum/guppyft/issues/501)) ([7a2e669](https://github.com/Quantinuum/guppyft/commit/7a2e669ea7b3b951467bb00d6f492c25d827d403))
* Update names and documentation for Iceberg rotation ops ([#498](https://github.com/Quantinuum/guppyft/issues/498)) ([2caa102](https://github.com/Quantinuum/guppyft/commit/2caa102a86a0e4a2cdcfd5725d67c7b3e3853250))
* Upgrade to guppylang v1.2 ([#480](https://github.com/Quantinuum/guppyft/issues/480))

## [0.4.0](https://github.com/Quantinuum/guppyft/compare/v0.3.1...v0.4.0) (2026-10-20)


### ⚠ BREAKING CHANGES

* Add support for `LogicalBlock` in verifier ([#199](https://github.com/Quantinuum/guppyft/issues/199))
* Annotate full Steane params in encoding metadata ([#465](https://github.com/Quantinuum/guppyft/issues/465))
* Extract op defs in Iceberg op extension Python bindings ([#458](https://github.com/Quantinuum/guppyft/issues/458))

### Features

* Add support for `LogicalBlock` in verifier ([#199](https://github.com/Quantinuum/guppyft/issues/199)) ([eb45488](https://github.com/Quantinuum/guppyft/commit/eb45488de365b31296dad8bfb41701118e164a11))
* Add unsupported extensions to `ReplacementCompiler` ([#464](https://github.com/Quantinuum/guppyft/issues/464)) ([dc5b86f](https://github.com/Quantinuum/guppyft/commit/dc5b86fccffc3f364f2052b06047ea73c278b4f4))
* Annotate full Steane params in encoding metadata ([#465](https://github.com/Quantinuum/guppyft/issues/465)) ([550cfbb](https://github.com/Quantinuum/guppyft/commit/550cfbbabcbd984b85884f663a7e5b22b0c10a15))


### Bug Fixes

* Add a `CustomInoutCallCompiler` for borrow and restore operations ([#471](https://github.com/Quantinuum/guppyft/issues/471)) ([e8805e1](https://github.com/Quantinuum/guppyft/commit/e8805e1140393408c981c99247299e0eaa2b60ee))
* Register Iceberg logical bindings with op definition instead of instantiation ([#460](https://github.com/Quantinuum/guppyft/issues/460)) ([f532abc](https://github.com/Quantinuum/guppyft/commit/f532abc1ba21384e74246c2ec59799308348d695))
* Unpack options for nested type replacements during op replacement ([#461](https://github.com/Quantinuum/guppyft/issues/461)) ([1a68c18](https://github.com/Quantinuum/guppyft/commit/1a68c18416f9be02667a284f4f0edbb6fe99f309))


### Documentation

* Correct docstring for Steane types extension ([#462](https://github.com/Quantinuum/guppyft/issues/462)) ([221af1e](https://github.com/Quantinuum/guppyft/commit/221af1efbf9d7c551614621ae53498559a21a208))
* Correct docstrings for Steane Y and Z ([#463](https://github.com/Quantinuum/guppyft/issues/463)) ([65c5b82](https://github.com/Quantinuum/guppyft/commit/65c5b82540b446540ac18a5ddc782cf257d184d6))
* Update old quantinuum-dev URLs ([#477](https://github.com/Quantinuum/guppyft/issues/477)) ([692f1bc](https://github.com/Quantinuum/guppyft/commit/692f1bc08a200e9147d3a05e912367a515c35a01))


### Code Refactoring

* Extract op defs in Iceberg op extension Python bindings ([#458](https://github.com/Quantinuum/guppyft/issues/458)) ([a5b44b2](https://github.com/Quantinuum/guppyft/commit/a5b44b2618f98cf06e83f573b01f029474239f97))

## [0.3.1](https://github.com/Quantinuum/guppyft/compare/v0.3.0...v0.3.1) (2026-10-09)


### Bug Fixes

* Add missing local dependencies in the Iceberg ops ([#453](https://github.com/Quantinuum/guppyft/issues/453)) ([a5230e9](https://github.com/Quantinuum/guppyft/commit/a5230e9b60467b5e222a56b2f52539ca2c1f6c6b))

## [0.3.0](https://github.com/Quantinuum/guppyft/compare/v0.2.0...v0.3.0) (2026-10-08)


### ⚠ BREAKING CHANGES

* Remove static-index ops from Iceberg extension ([#449](https://github.com/Quantinuum/guppyft/issues/449))
* Allow checking whether an extension is fully eliminated after implementing ops ([#441](https://github.com/Quantinuum/guppyft/issues/441))

### Features

* Add compile method to `SteaneInstance` ([#443](https://github.com/Quantinuum/guppyft/issues/443)) ([61b93fd](https://github.com/Quantinuum/guppyft/commit/61b93fd33aba0481ef269909488f0aad43f88441))
* Allow checking whether an extension is fully eliminated after implementing ops ([#441](https://github.com/Quantinuum/guppyft/issues/441)) ([658c08b](https://github.com/Quantinuum/guppyft/commit/658c08b1fae725fb263fa5e01d7d1993a7f26abc))
* Allow registering op replacements with op def ([#425](https://github.com/Quantinuum/guppyft/issues/425)) ([9fe206c](https://github.com/Quantinuum/guppyft/commit/9fe206cd9b55a7fd08b6136d199648531d093f11))
* Remove static-index ops from Iceberg extension ([#449](https://github.com/Quantinuum/guppyft/issues/449)) ([a396f08](https://github.com/Quantinuum/guppyft/commit/a396f08f3b400fa70bb8de8549b6cef8470de9f6))
* Resolve and remove unused hugr extensions in OpReplacer pass  ([#444](https://github.com/Quantinuum/guppyft/issues/444)) ([99d2a56](https://github.com/Quantinuum/guppyft/commit/99d2a56bbac21fd83592dbd7669d0e3052016a15))
* Steane `rz` op and logical binding ([#420](https://github.com/Quantinuum/guppyft/issues/420)) ([d6c4afb](https://github.com/Quantinuum/guppyft/commit/d6c4afb1e2732b6619ffebf3c5fa4de7370eb149))


### Bug Fixes

* Avoid redundant field names warning in replacement compiler ([#438](https://github.com/Quantinuum/guppyft/issues/438)) ([11cbe21](https://github.com/Quantinuum/guppyft/commit/11cbe21f89bab4d1b455be141ae63615d035cfd9))
* Preserve call location during global op synthesis ([#415](https://github.com/Quantinuum/guppyft/issues/415)) ([5d87069](https://github.com/Quantinuum/guppyft/commit/5d870699ac005ed87ee13b5676e93552cc5ce863))


### Documentation

* Document that just >= 1.46.0 is required ([#419](https://github.com/Quantinuum/guppyft/issues/419)) ([4f3d023](https://github.com/Quantinuum/guppyft/commit/4f3d023300b33cebec51677ecb3b215cbc4fbfc5))
* Fix `PreBlock.flag_outcomes` docstring ([#433](https://github.com/Quantinuum/guppyft/issues/433)) ([71e58bc](https://github.com/Quantinuum/guppyft/commit/71e58bc774ac53b3c212b899b757b06905c1b5fc))
* Use consistent math styling in docstrings for code_def module ([#422](https://github.com/Quantinuum/guppyft/issues/422)) ([3639a34](https://github.com/Quantinuum/guppyft/commit/3639a34bb6ee1ce46708679444ce912dbe346d79))

## [0.2.0](https://github.com/Quantinuum/guppyft/compare/v0.1.2...v0.2.0) (2026-09-17)


### ⚠ BREAKING CHANGES

* Make ancillas argument optional, rename to `n_impl_ancillas` ([#412](https://github.com/Quantinuum/guppyft/issues/412))
* Replace `num_` prefix with `n_` for consistency ([#409](https://github.com/Quantinuum/guppyft/issues/409))
* Make `identity_code` a private function ([#392](https://github.com/Quantinuum/guppyft/issues/392))

### Features

* Add `ComparatorRzDecomposer` pass to the `decompose` module ([#401](https://github.com/Quantinuum/guppyft/issues/401)) ([4c94ca9](https://github.com/Quantinuum/guppyft/commit/4c94ca96239eca13d8fef19991f8aefd9ffefb24))
* Return bytes from implement ops and encode ([#382](https://github.com/Quantinuum/guppyft/issues/382)) ([c587e14](https://github.com/Quantinuum/guppyft/commit/c587e14906461fd8090f3802d705df33d14b8a0b))


### Bug Fixes

* Call `_impl` function with `map_global` in `qec_cycle` for Steane encoding ([#394](https://github.com/Quantinuum/guppyft/issues/394)) ([84faa3a](https://github.com/Quantinuum/guppyft/commit/84faa3a7ea990ea1cd4bb1be8304c62095a77896))


### Documentation

* Add changelog and GitHub link to the sphinx docs ([#396](https://github.com/Quantinuum/guppyft/issues/396)) ([bd5e134](https://github.com/Quantinuum/guppyft/commit/bd5e13420e15578e8a98b1add8d691925be46750))
* Example notebook to demonstrate `ComparatorRzDecomposer` with Steane architecture ([#403](https://github.com/Quantinuum/guppyft/issues/403)) ([fcd130e](https://github.com/Quantinuum/guppyft/commit/fcd130e312138f7b5f936b331fa58245cd13a266))
* Export extension modules to allow API doc generation ([#386](https://github.com/Quantinuum/guppyft/issues/386)) ([5ba0161](https://github.com/Quantinuum/guppyft/commit/5ba0161972751c524cbb34ee9eaeea271e2bd976))
* Fix API references for Steane ([#410](https://github.com/Quantinuum/guppyft/issues/410)) ([6e5ac5f](https://github.com/Quantinuum/guppyft/commit/6e5ac5f24a830d5f78e2b9355bc4cb1978eea507))
* Improve the documentation of `verify` and `code_def` modules ([#340](https://github.com/Quantinuum/guppyft/issues/340)) ([d1f137a](https://github.com/Quantinuum/guppyft/commit/d1f137ae241f5b942139fa7ce3098ea62a3b5d9d))
* Recommend using `guppyft.verify` in the architecture developer guide ([#400](https://github.com/Quantinuum/guppyft/issues/400)) ([7ac0c7f](https://github.com/Quantinuum/guppyft/commit/7ac0c7fbcb94baa80561ce8840e5946ea59e9631))
* Set Ruff `pydocstyle` to Google style and update all docstrings ([#391](https://github.com/Quantinuum/guppyft/issues/391)) ([1a7c67d](https://github.com/Quantinuum/guppyft/commit/1a7c67d366c684429f8388b5832c1ef8a9f96c57))


### Code Refactoring

* Make `identity_code` a private function ([#392](https://github.com/Quantinuum/guppyft/issues/392)) ([14fff93](https://github.com/Quantinuum/guppyft/commit/14fff93d1803f220901c18bf56b163de5cdea654))
* Make ancillas argument optional, rename to `n_impl_ancillas` ([#412](https://github.com/Quantinuum/guppyft/issues/412)) ([f5e24f4](https://github.com/Quantinuum/guppyft/commit/f5e24f44380c1773fcede75f5bf1d32b82687b90))
* Replace `num_` prefix with `n_` for consistency ([#409](https://github.com/Quantinuum/guppyft/issues/409)) ([96ef34e](https://github.com/Quantinuum/guppyft/commit/96ef34e3ed9ea78c7ed7fdd1e16db39f6b51238b))

## [0.1.2](https://github.com/Quantinuum/guppyft/compare/v0.1.1...v0.1.2) (2026-09-10)


### Documentation

* Add repo and homepage links to package description ([#372](https://github.com/Quantinuum/guppyft/issues/372)) ([44690df](https://github.com/Quantinuum/guppyft/commit/44690dfbfc892af8f5adaddf640cfbc117590105))
* Make a separate "getting started" page ([#376](https://github.com/Quantinuum/guppyft/issues/376)) ([3ddb5de](https://github.com/Quantinuum/guppyft/commit/3ddb5de687ca2354b9fc14452d88d657bbd5d956))
* Separate README and package descriptions ([#374](https://github.com/Quantinuum/guppyft/issues/374)) ([e7993af](https://github.com/Quantinuum/guppyft/commit/e7993af0f91e0e52ce9b87c34bcdfc9cf32f109f))
* Update README and DEVELOPMENT links ([#371](https://github.com/Quantinuum/guppyft/issues/371)) ([dea8de3](https://github.com/Quantinuum/guppyft/commit/dea8de36bf67a63ad7dc1c75a1413732738aafa6))

## [0.1.1](https://github.com/Quantinuum/guppyft/compare/v0.1.0...v0.1.1) (2026-09-09)

Re-releasing due to a version number clash with the empty name reservation package.


## [0.1.0](https://github.com/Quantinuum/guppyft/compare/v0.0.8...v0.1.0) (2026-09-09)


### ⚠ BREAKING CHANGES

* Remove RZ decomposition ([#361](https://github.com/Quantinuum/guppyft/issues/361))
* Move various utils into std library ([#349](https://github.com/Quantinuum/guppyft/issues/349))
* Refresh public API for Steane architecture and add `SteaneBuilder.from_params` method ([#343](https://github.com/Quantinuum/guppyft/issues/343))
* Minimise and clean up std types and ops ([#346](https://github.com/Quantinuum/guppyft/issues/346))
* Minimize Clifford testing interface and add example notebook ([#200](https://github.com/Quantinuum/guppyft/issues/200))

### Features

* Minimize Clifford testing interface and add example notebook ([#200](https://github.com/Quantinuum/guppyft/issues/200)) ([4724a19](https://github.com/Quantinuum/guppyft/commit/4724a1999aae1783632331e3727aca9e54c5611f))
* RZ synthesis based on comparators ([#271](https://github.com/Quantinuum/guppyft/issues/271)) ([3694c7c](https://github.com/Quantinuum/guppyft/commit/3694c7c90fe70908fb4a8447883bd578ecf83fd3))


### Bug Fixes

* Support replacing copyable types with linear types when replacing ops ([#253](https://github.com/Quantinuum/guppyft/issues/253)) ([b20fe88](https://github.com/Quantinuum/guppyft/commit/b20fe88164863fb43eca3a827ac0904ef91c9f47))


### Documentation

* Add API docs for global state helpers ([#333](https://github.com/Quantinuum/guppyft/issues/333)) ([9f22f9d](https://github.com/Quantinuum/guppyft/commit/9f22f9d383b9e6e54fb9bd9c5787cf0dd18c0ec1))
* Add introduction section to home page ([#306](https://github.com/Quantinuum/guppyft/issues/306)) ([3989923](https://github.com/Quantinuum/guppyft/commit/3989923f2c5df1937d3c50a33c0806e2d438c21a))
* Add missing links in the starting page ([#365](https://github.com/Quantinuum/guppyft/issues/365)) ([abd1048](https://github.com/Quantinuum/guppyft/commit/abd10485bcce69399d13189c09e56e3de5f3e3e9))
* Add module-level docstrings ([#331](https://github.com/Quantinuum/guppyft/issues/331)) ([4f44452](https://github.com/Quantinuum/guppyft/commit/4f44452b1bafc76b1994c021937a7527b7787bc1))
* Architecture development guide ([#304](https://github.com/Quantinuum/guppyft/issues/304)) ([e7cad50](https://github.com/Quantinuum/guppyft/commit/e7cad5015ccbabb29c17bfe53a3e570838cb73b9))
* Embed example notebooks into the sphinx docs ([#320](https://github.com/Quantinuum/guppyft/issues/320)) ([c9ea7f1](https://github.com/Quantinuum/guppyft/commit/c9ea7f1cef058dec42a3b1272f29a3081c86d80d))
* Example notebook for Steane encoding ([#302](https://github.com/Quantinuum/guppyft/issues/302)) ([8d934cf](https://github.com/Quantinuum/guppyft/commit/8d934cfa4c9d1c86d8c9eca8e38744df4766a302))
* Example notebook on how to write logical programs ([#338](https://github.com/Quantinuum/guppyft/issues/338)) ([05c94f2](https://github.com/Quantinuum/guppyft/commit/05c94f217b4c162385efa368f34a47d41d4786b6))
* Fix links to `PreBlock` and `StateFactory` ([#360](https://github.com/Quantinuum/guppyft/issues/360)) ([20b95c7](https://github.com/Quantinuum/guppyft/commit/20b95c7863eba0e1318e2bf82c0e3a9ae039f08d))
* fix some maths formatting in docstrings ([#335](https://github.com/Quantinuum/guppyft/issues/335)) ([0fbdb72](https://github.com/Quantinuum/guppyft/commit/0fbdb722dd229cb4444ed3c78dff9f256007f43f))
* Fix typo in README ([#354](https://github.com/Quantinuum/guppyft/issues/354)) ([ac6231a](https://github.com/Quantinuum/guppyft/commit/ac6231a2f0266ae69d857dc859f1613cdbd0a814))
* Update README with example and links to documentation ([#351](https://github.com/Quantinuum/guppyft/issues/351)) ([3f4d2ac](https://github.com/Quantinuum/guppyft/commit/3f4d2ac5b5c0bb23246d767839f6ca6d33d54639))
* Use sentence case in heading for consistency ([#363](https://github.com/Quantinuum/guppyft/issues/363)) ([3aa63a9](https://github.com/Quantinuum/guppyft/commit/3aa63a982535227fa38ed7bcc743b6a160c06d5b))


### Code Refactoring

* Minimise and clean up std types and ops ([#346](https://github.com/Quantinuum/guppyft/issues/346)) ([96ba9e2](https://github.com/Quantinuum/guppyft/commit/96ba9e297549c6acd048128fe235ec65d7cbc8cf))
* Move various utils into std library ([#349](https://github.com/Quantinuum/guppyft/issues/349)) ([9dabe25](https://github.com/Quantinuum/guppyft/commit/9dabe25b7f5554047f91f326575046f7c1695748))
* Refresh public API for Steane architecture and add `SteaneBuilder.from_params` method ([#343](https://github.com/Quantinuum/guppyft/issues/343)) ([faa74f3](https://github.com/Quantinuum/guppyft/commit/faa74f329c48a08d2de2848a0afbf94372165990))
* Remove RZ decomposition ([#361](https://github.com/Quantinuum/guppyft/issues/361)) ([59cb4fa](https://github.com/Quantinuum/guppyft/commit/59cb4fa3fd7cf61af0fe2a1da8fff886ff4f2bd5))

## [0.0.8](https://github.com/Quantinuum/guppyft/compare/v0.0.7...v0.0.8) (2026-09-04)


### ⚠ BREAKING CHANGES

* Avoid magic strings when setting QEC policy operation costs ([#301](https://github.com/Quantinuum/guppyft/issues/301))
* Support Hugr content reactive implement ops passes ([#279](https://github.com/Quantinuum/guppyft/issues/279))
* Rename Steane magic preparation and injection to reduce verbosity ([#286](https://github.com/Quantinuum/guppyft/issues/286))
* Inline state factory conf for the Steane code ([#277](https://github.com/Quantinuum/guppyft/issues/277))
* Rename replace encoder to replacement compiler ([#276](https://github.com/Quantinuum/guppyft/issues/276))
* Move logical operations into code-first modules and reduce their API ([#274](https://github.com/Quantinuum/guppyft/issues/274))

### Features

* Check ability to encode / compile before running ([#281](https://github.com/Quantinuum/guppyft/issues/281)) ([6a53c77](https://github.com/Quantinuum/guppyft/commit/6a53c77de2906fb0e6756c061cc8d3a038f7ec00))
* Support CZ gate in Steane code ([#297](https://github.com/Quantinuum/guppyft/issues/297)) ([e1d2b00](https://github.com/Quantinuum/guppyft/commit/e1d2b008c73701e58fdcc6839d90b9fca5b60dde))
* Support Hugr content reactive implement ops passes ([#279](https://github.com/Quantinuum/guppyft/issues/279)) ([3c720d4](https://github.com/Quantinuum/guppyft/commit/3c720d47379b47c354f81cb9dcfc4a86474eea2c))


### Bug Fixes

* Filter type replacements by extensions carried in the encoded hugr ([#275](https://github.com/Quantinuum/guppyft/issues/275)) ([dc9e05d](https://github.com/Quantinuum/guppyft/commit/dc9e05d82387f764d46fba7435f2ca7485c7479b))


### Documentation

* Add landing page with getting started example ([#267](https://github.com/Quantinuum/guppyft/issues/267)) ([a2a9c70](https://github.com/Quantinuum/guppyft/commit/a2a9c70ac23f9c4fb758d3a8a0273ff711073d54))
* Improve formatting and grammar in `encode()` docstring ([#284](https://github.com/Quantinuum/guppyft/issues/284)) ([2fdbb74](https://github.com/Quantinuum/guppyft/commit/2fdbb74abe67a0f940c5a2c70828363b7b5d7dd4))


### Code Refactoring

* Avoid magic strings when setting QEC policy operation costs ([#301](https://github.com/Quantinuum/guppyft/issues/301)) ([6e5ad26](https://github.com/Quantinuum/guppyft/commit/6e5ad2660cdf60d1da7d67f6034e4d7de299a7b5))
* Inline state factory conf for the Steane code ([#277](https://github.com/Quantinuum/guppyft/issues/277)) ([72fb199](https://github.com/Quantinuum/guppyft/commit/72fb1999a73fa6d53a8001155168c489888ee61c))
* Move logical operations into code-first modules and reduce their API ([#274](https://github.com/Quantinuum/guppyft/issues/274)) ([62a3b35](https://github.com/Quantinuum/guppyft/commit/62a3b355c7806d881a4a8755b8c060c28c598ff7))
* Rename replace encoder to replacement compiler ([#276](https://github.com/Quantinuum/guppyft/issues/276)) ([035b360](https://github.com/Quantinuum/guppyft/commit/035b360c9a62a844c06647c4c56a37b6a0164f8c))
* Rename Steane magic preparation and injection to reduce verbosity ([#286](https://github.com/Quantinuum/guppyft/issues/286)) ([914f199](https://github.com/Quantinuum/guppyft/commit/914f1992b45180e2e07bed3a3f35558113c3af32))

## [0.0.7](https://github.com/Quantinuum/guppyft/compare/v0.0.6...v0.0.7) (2026-08-28)


### ⚠ BREAKING CHANGES

* Add compound op replacements to ReplaceEncoder and implement t/tdg in Steane architecture ([#247](https://github.com/Quantinuum/guppyft/issues/247))

### Features

* Add compound op replacements to ReplaceEncoder and implement t/tdg in Steane architecture ([#247](https://github.com/Quantinuum/guppyft/issues/247)) ([7cc15a4](https://github.com/Quantinuum/guppyft/commit/7cc15a47a31bd240996551763f107065e02a0194))


### Bug Fixes

* Fix signature of try_measure_one_* instantiations ([#266](https://github.com/Quantinuum/guppyft/issues/266)) ([754d580](https://github.com/Quantinuum/guppyft/commit/754d58091e15c25f6ad5d101ac44848d853483fe))

## [0.0.6](https://github.com/Quantinuum/guppyft/compare/v0.0.5...v0.0.6) (2026-08-28)


### ⚠ BREAKING CHANGES

* Add Steane op for invoking QEC cycles ([#255](https://github.com/Quantinuum/guppyft/issues/255))
* Rework Steane spec to builder pattern and add methods for QEC policy and state factories ([#238](https://github.com/Quantinuum/guppyft/issues/238))

### Features

* Add Steane op for invoking QEC cycles ([#255](https://github.com/Quantinuum/guppyft/issues/255)) ([1a8bca3](https://github.com/Quantinuum/guppyft/commit/1a8bca3cf395a1dd1ed3e90dce60d58321f3fb03))
* Add Y, S, Sdg to Steane architecture and test all primitives with verifier ([#245](https://github.com/Quantinuum/guppyft/issues/245)) ([f7796f3](https://github.com/Quantinuum/guppyft/commit/f7796f3821dfc8d92fed0f04a209d635963d4064))
* Instantiate concrete signatures in Iceberg Python bindings ([#259](https://github.com/Quantinuum/guppyft/issues/259)) ([3f93314](https://github.com/Quantinuum/guppyft/commit/3f933149f84a6bb2af6371994e80e205d89cb6b9))
* Rework Steane spec to builder pattern and add methods for QEC policy and state factories ([#238](https://github.com/Quantinuum/guppyft/issues/238)) ([6d20da5](https://github.com/Quantinuum/guppyft/commit/6d20da5a102db637a656c894aaba096f8b782218))


### Documentation

* Add sphinx API docs ([#226](https://github.com/Quantinuum/guppyft/issues/226)) ([e833d78](https://github.com/Quantinuum/guppyft/commit/e833d78b1d89eb49d647b9611cd9bb995449a852))

## [0.0.5](https://github.com/Quantinuum/guppyft/compare/v0.0.4...v0.0.5) (2026-08-18)


### Features

* Add fallible dynamic qubit allocation to Iceberg extension ([#227](https://github.com/Quantinuum/guppyft/issues/227)) ([0b72127](https://github.com/Quantinuum/guppyft/commit/0b72127d843f767228ddfac46c3ebf1b77f007d1))

## [0.0.4](https://github.com/Quantinuum/guppyft/compare/v0.0.3...v0.0.4) (2026-08-14)


### Features

* Add QEC cycle policy to Steane architecture with Steane and Knill primitives ([#214](https://github.com/Quantinuum/guppyft/issues/214)) ([06205c9](https://github.com/Quantinuum/guppyft/commit/06205c98b59efacfcb415d2a944cb7565d68616b))
* Reduce serialisation roundtrips in implement ops and offer serialised byte result ([#220](https://github.com/Quantinuum/guppyft/issues/220)) ([59c480d](https://github.com/Quantinuum/guppyft/commit/59c480d8b76e92ed6c383bcd4c673f2c8e343b8a))
* Support more Steane operations during encoding ([#219](https://github.com/Quantinuum/guppyft/issues/219)) ([ece72a1](https://github.com/Quantinuum/guppyft/commit/ece72a1c96c9c6e219c55fa2e00b099c6f745e57))


### Bug Fixes

* Ensure build wrapper is a function definition ([#222](https://github.com/Quantinuum/guppyft/issues/222)) ([3b34c50](https://github.com/Quantinuum/guppyft/commit/3b34c50b30c92ef0bbeea033ca2bd79b6b2309f3))

## [0.0.3](https://github.com/Quantinuum/guppyft/compare/v0.0.2...v0.0.3) (2026-08-12)


### ⚠ BREAKING CHANGES

* Add type replacements input to replace encoder ([#211](https://github.com/Quantinuum/guppyft/issues/211))
* Add convenience instantiation to Iceberg qubit type ([#208](https://github.com/Quantinuum/guppyft/issues/208))

### Features

* Add convenience instantiation to Iceberg qubit type ([#208](https://github.com/Quantinuum/guppyft/issues/208)) ([b1f2341](https://github.com/Quantinuum/guppyft/commit/b1f2341f19342d78c23f91210dc9b6399121cefe))
* Add decode op and measurement type to Steane extensions ([#194](https://github.com/Quantinuum/guppyft/issues/194)) ([bddb7d0](https://github.com/Quantinuum/guppyft/commit/bddb7d0cd093071604058707c23c8893b961e2ed))
* Add encoder spec and encoding pass for Steane architecture ([#158](https://github.com/Quantinuum/guppyft/issues/158)) ([e9eb7d3](https://github.com/Quantinuum/guppyft/commit/e9eb7d3c352af7d46adc5a4f297519f44bc42905))
* Add state factories and use for Steane zero state ([#209](https://github.com/Quantinuum/guppyft/issues/209)) ([63e0a55](https://github.com/Quantinuum/guppyft/commit/63e0a557e42d02e9fec107881558a49469d72ae4))
* Add type replacements input to replace encoder ([#211](https://github.com/Quantinuum/guppyft/issues/211)) ([88e8fb5](https://github.com/Quantinuum/guppyft/commit/88e8fb59de7066f46486a45d651a9cae4f408d20))
* Annotate encoding for packages ([#210](https://github.com/Quantinuum/guppyft/issues/210)) ([51fa095](https://github.com/Quantinuum/guppyft/commit/51fa09592f511cf28d8d0e84de0dc46d8b6144bc))

## [0.0.2](https://github.com/Quantinuum/guppyft/compare/v0.0.1...v0.0.2) (2026-08-07)


### Features

* Add `LogicalMeasurement` type and `decode` op in `guppyft.std` extension ([#145](https://github.com/Quantinuum/guppyft/issues/145)) ([6fbbc45](https://github.com/Quantinuum/guppyft/commit/6fbbc4579f4bd9e2df24d9b38795031d51069026))
* Add `PreBlock` type and ops to Iceberg extension and bindings ([#139](https://github.com/Quantinuum/guppyft/issues/139)) ([b44bdcf](https://github.com/Quantinuum/guppyft/commit/b44bdcfac52f04b6c54b672e9928e498a80f473f))
* Add rust fix/format to justfile ([#162](https://github.com/Quantinuum/guppyft/issues/162)) ([8617618](https://github.com/Quantinuum/guppyft/commit/86176189918bf8c58236c847faee7a0838e9f6b1))
* add verifier for logical Cliffords ([#52](https://github.com/Quantinuum/guppyft/issues/52)) ([e6b6c0a](https://github.com/Quantinuum/guppyft/commit/e6b6c0a8a7c5bc294f83eb297a29c8390b86137a))
* Extensions for Steane logical ops and types ([#131](https://github.com/Quantinuum/guppyft/issues/131)) ([c7c7041](https://github.com/Quantinuum/guppyft/commit/c7c7041863b0937a15c174fcec647901497c20e3))


### Bug Fixes

* Fix guppy binding of BorrowedBlock ([#142](https://github.com/Quantinuum/guppyft/issues/142)) ([df32f7a](https://github.com/Quantinuum/guppyft/commit/df32f7a1399b6fab25379587de25c00c8a4709ac))


### Documentation

* Add development guide ([#163](https://github.com/Quantinuum/guppyft/issues/163)) ([342d568](https://github.com/Quantinuum/guppyft/commit/342d5689bc781538b9b424502b3e876e15ff93b8))

## 0.0.1 (2026-07-09)


### ⚠ BREAKING CHANGES

* Rename angle parameter to phase ([#125](https://github.com/Quantinuum/guppyft/issues/125))
* Custom op checker and compiler for `with` and `map` global ops ([#60](https://github.com/Quantinuum/guppyft/issues/60))
* Rework encoder pass ([#29](https://github.com/Quantinuum/guppyft/issues/29))
* Add support for linear input arguments, use `concrete` function to derive inputs for HUGR op ([#25](https://github.com/Quantinuum/guppyft/issues/25))
* Remove global swap, add global `with` and `map` ([#11](https://github.com/Quantinuum/guppyft/issues/11))
* Auto generate declarations for operations ([#8](https://github.com/Quantinuum/guppyft/issues/8))
* Encoder specs provide wrapper functions instead of setup and teardown ([#6](https://github.com/Quantinuum/guppyft/issues/6))
* Introduce existing encoder pass from Rust and Python ([#1](https://github.com/Quantinuum/guppyft/issues/1))

### Features

* Add dynamic logical qubits, borrowed blocks and associated operations to the Iceberg extension ([#70](https://github.com/Quantinuum/guppyft/issues/70)) ([426c170](https://github.com/Quantinuum/guppyft/commit/426c170baf167f3fc9c28759bfea8b86c40490ab))
* Add Guppy bindings for Iceberg extension ([#61](https://github.com/Quantinuum/guppyft/issues/61)) ([8d47352](https://github.com/Quantinuum/guppyft/commit/8d473525921b3c75560e4ce409a4622bb0bef41a))
* Add Iceberg extension ([#42](https://github.com/Quantinuum/guppyft/issues/42)) ([0438129](https://github.com/Quantinuum/guppyft/commit/0438129c783b309405e0028690c033f08dda9fcf))
* Add more ops to Iceberg extension ([#120](https://github.com/Quantinuum/guppyft/issues/120)) ([2ff7f3c](https://github.com/Quantinuum/guppyft/commit/2ff7f3cfe48c053966e280037d9deb1939540c70))
* Add support for linear input arguments, use `concrete` function to derive inputs for HUGR op ([#25](https://github.com/Quantinuum/guppyft/issues/25)) ([3095687](https://github.com/Quantinuum/guppyft/commit/3095687ee7132529a2a38e9536b9c693eb66cc13))
* Add support for tuple type as the global variable. ([#107](https://github.com/Quantinuum/guppyft/issues/107)) ([3fb71ab](https://github.com/Quantinuum/guppyft/commit/3fb71ab03c3c874629b7f18a272264c3df12e87a))
* Allow configuring all tket passes that are run during encoding ([#7](https://github.com/Quantinuum/guppyft/issues/7)) ([9148c2c](https://github.com/Quantinuum/guppyft/commit/9148c2ccf0778510d0589e28b37b7c93a53fe5a6))
* Auto generate declarations for operations ([#8](https://github.com/Quantinuum/guppyft/issues/8)) ([2536840](https://github.com/Quantinuum/guppyft/commit/25368408a63a00b80d655462f20c8daaa6d59343))
* Custom op checker and compiler for `with` and `map` global ops ([#60](https://github.com/Quantinuum/guppyft/issues/60)) ([7b333b0](https://github.com/Quantinuum/guppyft/commit/7b333b073b2dd8ef8557d5eec0140ad1e66db9ec))
* Derive type replacements from implementation signatures and allow ops with custom instantiations ([#122](https://github.com/Quantinuum/guppyft/issues/122)) ([bc95f3a](https://github.com/Quantinuum/guppyft/commit/bc95f3adb4728d969367d198a7026e75f90ff009))
* Make `measure_all` return a future array of bool ([#51](https://github.com/Quantinuum/guppyft/issues/51)) ([39ac934](https://github.com/Quantinuum/guppyft/commit/39ac934c05fc2e7ae215923364975530d3d77427))
* Remove global swap, add global `with` and `map` ([#11](https://github.com/Quantinuum/guppyft/issues/11)) ([c34cbb7](https://github.com/Quantinuum/guppyft/commit/c34cbb7433e1746caa90b2fbf005055685322fc7))
* Rename angle parameter to phase ([#125](https://github.com/Quantinuum/guppyft/issues/125)) ([e9da53c](https://github.com/Quantinuum/guppyft/commit/e9da53cb8e88495081287a8ad57aba365c0ed37d))
* Replace `Measurement` type with `bool` during `implement_ops` pass and force early read ([#92](https://github.com/Quantinuum/guppyft/issues/92)) ([3ebe29c](https://github.com/Quantinuum/guppyft/commit/3ebe29ce8bcaab798fe8d649c7c674790691da87))
* Restore `CustomValidator` for Iceberg ops ([#103](https://github.com/Quantinuum/guppyft/issues/103)) ([de33300](https://github.com/Quantinuum/guppyft/commit/de333006bebe25eb0d5d46be2da4bb0358d9bb66))
* Use `BorrowArray` instead of `Array` for result of `measure_all()`. ([#59](https://github.com/Quantinuum/guppyft/issues/59)) ([556341d](https://github.com/Quantinuum/guppyft/commit/556341d1d284e86df27fdebfdf455e5c4621d283))
* Use future-bool types throughout ([#57](https://github.com/Quantinuum/guppyft/issues/57)) ([a90a404](https://github.com/Quantinuum/guppyft/commit/a90a404915d858bc4630a59740effa88ce280aa5))


### Bug Fixes

* Remove `CustomValidator` for Iceberg ops ([#83](https://github.com/Quantinuum/guppyft/issues/83)) ([3e25a1b](https://github.com/Quantinuum/guppyft/commit/3e25a1ba3d8a99355fb45754605a9ff74bcc906f))
* Silence failure for missing HUGR extensions when preparing ops for encoding ([#22](https://github.com/Quantinuum/guppyft/issues/22)) ([59e87fe](https://github.com/Quantinuum/guppyft/commit/59e87fe859fd1187ad228d0883777199126afa20))
* Upgrade to latest dependencies and remove git repository references ([#87](https://github.com/Quantinuum/guppyft/issues/87)) ([7485d79](https://github.com/Quantinuum/guppyft/commit/7485d79f4019c6fa71efd6b254aa4ee4ec94a2a6))


### Documentation

* Add README ([#18](https://github.com/Quantinuum/guppyft/issues/18)) ([bb76707](https://github.com/Quantinuum/guppyft/commit/bb767073310a215b1dee0c902d1ab71c26cc6adb))
* Improve docstrings for non-destructive measurement ops. ([#50](https://github.com/Quantinuum/guppyft/issues/50)) ([7c03f9d](https://github.com/Quantinuum/guppyft/commit/7c03f9d94f89834bf33127bcd7d226f29594f319))


### Code Refactoring

* Encoder specs provide wrapper functions instead of setup and teardown ([#6](https://github.com/Quantinuum/guppyft/issues/6)) ([847b4e4](https://github.com/Quantinuum/guppyft/commit/847b4e437dd75afa4a41754b3be18dfb957e168d))
* Introduce existing encoder pass from Rust and Python ([#1](https://github.com/Quantinuum/guppyft/issues/1)) ([3b996c0](https://github.com/Quantinuum/guppyft/commit/3b996c05d759beb92d9c4f2b9755eba1538d753a))
* Rework encoder pass ([#29](https://github.com/Quantinuum/guppyft/issues/29)) ([af9836d](https://github.com/Quantinuum/guppyft/commit/af9836d495e2b71ac8228a84584973de02438665))
