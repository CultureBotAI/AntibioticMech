# Review batches · 31 December 2026

Copied 150 review pairs from 15 pull request heads onto main `9186bd13ac2008ca34430c8e5ea92612c6a77eb4`. The first local commit is `5a7176f820abba7291ec2a0bbf95b7b4b2685e72`. Each head supplied ten pairs and none of its commits became parents of the import.

## What changed

The personal home prefix in the recorded paths became the literal token `$HOME`. This covers 103 occurrences in YAML and 114 in Markdown across 47 pairs. The rest of each path stays intact. The commands remain historical evidence and were never executed for this import.

The replacement changed 94 files in 47 pairs. The other 206 files are byte-identical to their source blobs. No review text was regenerated. All 300 files retain mode `100644`.

## Open correction issues

These issues remain open on the source repository. The entries below describe only the selected heads. The import preserves the saved findings, including known disagreements.

| Issue | Scope in this import |
|---|---|
| [#1402](https://github.com/CultureBotAI/AntibioticMech/issues/1402) | Personal directories in adapter commands and other saved text. All 15 batches contain this pattern. The prefix is replaced in both formats here. The original PRs and repository checks are unchanged. |
| [#1403](https://github.com/CultureBotAI/AntibioticMech/issues/1403) | Five of the six named invalid-representation findings are included. The heads already say `blocker` for deoxyviolacein (#1201), erdasporines A and B (#1206), etrasimod (#1208) and fellutanine (#1209). Lugdunin (#1227) is outside this import. Related earlier flags appear below. |
| [#1405](https://github.com/CultureBotAI/AntibioticMech/issues/1405) | The #1192 head already cites row 946 for cellocidin in both formats. That row holds CHEBI:51763 in the captured inventory. |
| [#1408](https://github.com/CultureBotAI/AntibioticMech/issues/1408) | Four disagreements remain. Deoxyviolacein (#1201) and both erdasporines (#1206) still say major in the summary. Fellutanine (#1209) still argues for major in the normalization reason. Each saved severity is blocker. Etrasimod (#1208) distinguishes the native rating. Lugdunin (#1227) is outside this import. |

### Earlier findings related to #1403

Earlier batch reviews also flagged these 14 locations in 11 heads under the same rubric. I checked that each still says `major`. These are additional to the six examples named in the issue. No scientific reassessment was performed.

| PR | Saved severity in the copied file |
|---|---|
| #1166 | `reviews/structured/20261021T070818Z-chebi-62219-hhq-review/review.yaml:647` |
| #1168 | `reviews/structured/20261021T073949Z-chebi-140434-cis-indolyl-vinyl-isonitrile-review/review.yaml:656` |
| #1169 | `reviews/structured/20261021T074702Z-4-3-4-5-tribromo-1h-pyrrol-2-yl-methyl-phenol/review.yaml:627` |
| #1169 | `reviews/structured/20261021T075343Z-5-bromo-8-methoxy-1-methyl-beta-carboline/review.yaml:663` |
| #1170 | `reviews/structured/20261021T080138Z-chebi-28281-5-methoxyindole-3-acetic-acid-review/review.yaml:595` |
| #1171 | `reviews/structured/20261021T081345Z-chebi-195240-6-methoxy-2-benzoxazolinone-review/review.yaml:635` |
| #1173 | `reviews/structured/20261021T084934Z-ambiguine-h-review/review.yaml:465` |
| #1173 | `reviews/structured/20261021T084940Z-ambiguine-i-review/review.yaml:469` |
| #1178 | `reviews/structured/20261021T100525Z-bacitracin-a/review.yaml:705` |
| #1180 | `reviews/structured/20261021T102409Z-bleomycin-a2/review.yaml:749` |
| #1182 | `reviews/structured/20261021T103150Z-bromodeoxytopsentin/review.yaml:663` |
| #1182 | `reviews/structured/20261021T103611Z-calcimycin-review/review.yaml:489` |
| #1186 | `reviews/structured/20261021T111053Z-cefatrizine/review.yaml:644` |
| #1192 | `reviews/structured/20261021T122743Z-ceftriaxone-review/review.yaml:735` |

## Source revisions

The counts compare source files with the imported copies. Each batch has 20 files.

| PR | Head commit | Changed files | Prefix replacements |
|---|---|---:|---:|
| #1166 | `d94d2f06cde5400d7f56bfacd72d9d149136c30e` | 6 | 19 |
| #1168 | `79f6523f355a560bae2a97206887576d0755388c` | 8 | 12 |
| #1169 | `83ade821b7097fce189823f906ea23c0af0009b6` | 8 | 16 |
| #1170 | `2bae3608d0fabae26b71b6323c2e8959dc42e40d` | 4 | 10 |
| #1171 | `c932d58822591139d7cd41862d2b2ac83e7e16fe` | 8 | 12 |
| #1173 | `a11a9629dfffc5d39dc6727686cb86891e6484e2` | 6 | 18 |
| #1178 | `8c39dd7ff6b9ad202631a5c5a177925afa3c60b4` | 8 | 19 |
| #1180 | `e6fad021c9c2e9f76683c67ec26af7658880944d` | 6 | 21 |
| #1182 | `d9f117ba481fab7df9e4e0e3f3fc1abec333d130` | 6 | 16 |
| #1186 | `8385f88f02a037317669f2e9dc3d9ff319d092e4` | 4 | 6 |
| #1192 | `d4e34bac75019f1157adb76f3aae1d349e9b1857` | 4 | 16 |
| #1201 | `65c5d1a5a02515c50a6b41c84adbffbfbc6943af` | 2 | 2 |
| #1206 | `158009da775629de42efb495819a051002cd941a` | 10 | 12 |
| #1208 | `ddc7e908200143195afd8ad7477aadf2e7192b56` | 10 | 26 |
| #1209 | `893e024ada951e71c2c90790526eb0e82e3aae16` | 4 | 12 |

## File checksums

SHA-256 covers the full file bytes, including line endings. Old is the source head blob and new is the first local commit blob. Equal values identify unchanged copies. Paths are relative to the repository root.

### PR #1166

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T070047Z-oxoline-dihydrate-review/review.md` | `4515cdfc85bdd940913a3cd67159ec08cf0429e54c9eacf975cfa158487f5417` | `4515cdfc85bdd940913a3cd67159ec08cf0429e54c9eacf975cfa158487f5417` |
| `reviews/structured/20261021T070047Z-oxoline-dihydrate-review/review.yaml` | `fee0e5523ab4967c5cd9dc6f1ba15824b6532d820a8669c1a81b53c07d389e0f` | `fee0e5523ab4967c5cd9dc6f1ba15824b6532d820a8669c1a81b53c07d389e0f` |
| `reviews/structured/20261021T070119Z-2-4-diamino-6-7-diisopropylpteridine/review.md` | `08538378d3dd6092c7ab615c38239675a20fc66c2cd493c66a05e85ed4e91f17` | `08538378d3dd6092c7ab615c38239675a20fc66c2cd493c66a05e85ed4e91f17` |
| `reviews/structured/20261021T070119Z-2-4-diamino-6-7-diisopropylpteridine/review.yaml` | `9aca22c42b2888d7eeec6f28f14be370dd0f0c70d6fdc22cd89b39376a3a3950` | `9aca22c42b2888d7eeec6f28f14be370dd0f0c70d6fdc22cd89b39376a3a3950` |
| `reviews/structured/20261021T070221Z-chebi-65777-chalcone-review/review.md` | `ef0623f6ab941385b7d4f7a394276317210f202d2dd40c119f3ede44388c59a1` | `ef0623f6ab941385b7d4f7a394276317210f202d2dd40c119f3ede44388c59a1` |
| `reviews/structured/20261021T070221Z-chebi-65777-chalcone-review/review.yaml` | `573d8b97b2d8afe63627f59399687856cd1708c479ef883192170d71cd0e57c0` | `573d8b97b2d8afe63627f59399687856cd1708c479ef883192170d71cd0e57c0` |
| `reviews/structured/20261021T070455Z-2-4-dihydroxy-3-methyl-6-2-oxopropyl-benzaldehyde/review.md` | `50d696601e85f1bafee01d1c768df1f197e98b981ff1f5801054dd4d6f99ff7e` | `50d696601e85f1bafee01d1c768df1f197e98b981ff1f5801054dd4d6f99ff7e` |
| `reviews/structured/20261021T070455Z-2-4-dihydroxy-3-methyl-6-2-oxopropyl-benzaldehyde/review.yaml` | `abbf5c85e1d0d15b65fb46a4e3856f3fbeaa8f1787ee8f675997a98fc1642acd` | `abbf5c85e1d0d15b65fb46a4e3856f3fbeaa8f1787ee8f675997a98fc1642acd` |
| `reviews/structured/20261021T070509Z-chebi-65779-sulfinylbenzyl-review/review.md` | `57aea84f132f2a7e5aced154135987f601786506a36958e2943e39b020812608` | `57aea84f132f2a7e5aced154135987f601786506a36958e2943e39b020812608` |
| `reviews/structured/20261021T070509Z-chebi-65779-sulfinylbenzyl-review/review.yaml` | `d4c296198f59805e8863526d55cf5decdf0fa27d6c97cf6e5546cf431e9d0128` | `d4c296198f59805e8863526d55cf5decdf0fa27d6c97cf6e5546cf431e9d0128` |
| `reviews/structured/20261021T070631Z-2-deoxystreptamine-review/review.md` | `a843433ae21541788cce46ae59e1ffc0b8c7cc67876ee98f0964b51ecc7c0c7c` | `a843433ae21541788cce46ae59e1ffc0b8c7cc67876ee98f0964b51ecc7c0c7c` |
| `reviews/structured/20261021T070631Z-2-deoxystreptamine-review/review.yaml` | `9b98baf0df7e678c722728fff52dc335926bb35268e4b3ca194f931bae29ee30` | `9b98baf0df7e678c722728fff52dc335926bb35268e4b3ca194f931bae29ee30` |
| `reviews/structured/20261021T070759Z-2-heptyl-4-hydroxyquinoline-review/review.md` | `2357e9883249747e6f3d13297c90cda8df35dcf89d583bb84746e96b45026fb2` | `2357e9883249747e6f3d13297c90cda8df35dcf89d583bb84746e96b45026fb2` |
| `reviews/structured/20261021T070759Z-2-heptyl-4-hydroxyquinoline-review/review.yaml` | `1886656caa55ae9c84f7f96b3e85e6e474b335be4aa9045956c57b47bf78bdcd` | `1886656caa55ae9c84f7f96b3e85e6e474b335be4aa9045956c57b47bf78bdcd` |
| `reviews/structured/20261021T070818Z-chebi-62219-hhq-review/review.md` | `79e12d0ac84eb6e2f92478c67d5a4b43905877fa4b1ac383238b0b636767d27a` | `8b18f99b69d1eb75871daad783faef3546de1ea09803df9985a12f72c8c9c4f2` |
| `reviews/structured/20261021T070818Z-chebi-62219-hhq-review/review.yaml` | `e8990551d09fb5a5b4485f8d5535aa2ff5f7530f879ab7f461357608e1a46383` | `3a1f323141e6cb5ccf4a4495a5b6d645490bdc6c1de9b66b41320c80afa07288` |
| `reviews/structured/20261021T070925Z-2-methyldithio-pyridine-n-oxide/review.md` | `0c91d6a4ef1016326297a158b4d07607a42e709ded1cccf54898e808f05f953a` | `e5a8c53c8dd14814ab62891942fea492cb15620239717aaef22261da5054cd8a` |
| `reviews/structured/20261021T070925Z-2-methyldithio-pyridine-n-oxide/review.yaml` | `1e31642679b183570a888f09be80b63011da3e3c2da3a1bd0e04a2afea36f0e5` | `d033ee2081624f18c96685d3d7d5577545fba4fe8a5e621969c1ad02d7e29712` |
| `reviews/structured/20261021T070945Z-2-n-ethylnetilmicin-review/review.md` | `f26d22a304afa791a29bd1fe280e95b705ed5ac3c091ba67c1c2b72427145f00` | `8f32c08d64fe464e5a36b051afbb54ee255b0da4c4da84fba612eba9c41408e6` |
| `reviews/structured/20261021T070945Z-2-n-ethylnetilmicin-review/review.yaml` | `9dd5f77b08f4097a375e1f5c51c1d83547d262aaba4147cbe9997b24e5806c4d` | `e6f418b2f7f00c60ef1d550c8a472000d32c58f805d45d645b764538797e2040` |

### PR #1168

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T073009Z-3-6-diaminoacridine-monohydrochloride/review.md` | `a549f133cdb29e661d49c79ec7ce4be632723c8efc5fa4b1c4e4c9eceb6a0320` | `a549f133cdb29e661d49c79ec7ce4be632723c8efc5fa4b1c4e4c9eceb6a0320` |
| `reviews/structured/20261021T073009Z-3-6-diaminoacridine-monohydrochloride/review.yaml` | `62ea770e53c5e2ee8b19db8fb1b6c247786dccafde939cbbaaa1f2f5f5b93468` | `62ea770e53c5e2ee8b19db8fb1b6c247786dccafde939cbbaaa1f2f5f5b93468` |
| `reviews/structured/20261021T073701Z-3-6-diaminoacridine/review.md` | `3bb3091f58870ee74e8563f1ee12d279ab20a0f56011371b11ff7c4b38294f65` | `ffa65e8d9830fce9d763b9f5e7dc8bc24d5415fe8b400c86383c7a23f4722879` |
| `reviews/structured/20261021T073701Z-3-6-diaminoacridine/review.yaml` | `1ccbbeeaa617db413e7ea49cd5c0945189247775ba992b841c99f0eddc076287` | `e2381803a08e02ff7cbf2ca37ddb286ea48c6bb32190dc6ab7f2ef7200fc6bc6` |
| `reviews/structured/20261021T073718Z-isovanillic-acid/review.md` | `1c5a201f39eba676fc68cc9815ecd45e6e774ea1d0f5fbb74f562d6c6521a61d` | `1c5a201f39eba676fc68cc9815ecd45e6e774ea1d0f5fbb74f562d6c6521a61d` |
| `reviews/structured/20261021T073718Z-isovanillic-acid/review.yaml` | `dfb5aa4f28e50ac9504520a3bd3c3c6427df45df8ead497f8f1a762f8353e978` | `dfb5aa4f28e50ac9504520a3bd3c3c6427df45df8ead497f8f1a762f8353e978` |
| `reviews/structured/20261021T073738Z-chebi-171656-3-methylarginine-review/review.md` | `11b5a66087fc67b9bc00aeb9eca3a5268cbbe80c5cf43b1a8a0992ecd8e1586c` | `11b5a66087fc67b9bc00aeb9eca3a5268cbbe80c5cf43b1a8a0992ecd8e1586c` |
| `reviews/structured/20261021T073738Z-chebi-171656-3-methylarginine-review/review.yaml` | `d3846f596d3a5be7e2813fa5140596494fc8615e101585a02032d54bace94331` | `d3846f596d3a5be7e2813fa5140596494fc8615e101585a02032d54bace94331` |
| `reviews/structured/20261021T073812Z-3-methylorsellinic-acid/review.md` | `52360f38f034c6d916cf2190c829fa748a79a34d6fc0db9fb373900c7fa403ea` | `f1556a1dd216696ff24e4684482c284ea6fbda15c4c71fa898d860da279e5665` |
| `reviews/structured/20261021T073812Z-3-methylorsellinic-acid/review.yaml` | `88345dc3bd55057128acd396410c4b7fa53a0c63ff5c0dd546d6b1a2a9de8fe4` | `f3b165ce82a347142fa22a93657c042ea839b82a6d7c8de7cd9a60d6b61f1a78` |
| `reviews/structured/20261021T073830Z-arjunolic-acid-triglycoside-review/review.md` | `4e86da3e1b5b3ef6dec4559357007ed87e95eca6e215f98fbbfa75a156f76733` | `4e86da3e1b5b3ef6dec4559357007ed87e95eca6e215f98fbbfa75a156f76733` |
| `reviews/structured/20261021T073830Z-arjunolic-acid-triglycoside-review/review.yaml` | `f01b2ae292222235fbae56847b0cf46c9670dc491053034b29f1849dc1bb935c` | `f01b2ae292222235fbae56847b0cf46c9670dc491053034b29f1849dc1bb935c` |
| `reviews/structured/20261021T073854Z-maslinic-acid-triglycoside-review/review.md` | `fcb7f2fc4ed363ad4851f75fec4f72a0dfba15631d07473853a3e422dbf19f11` | `fcb7f2fc4ed363ad4851f75fec4f72a0dfba15631d07473853a3e422dbf19f11` |
| `reviews/structured/20261021T073854Z-maslinic-acid-triglycoside-review/review.yaml` | `b4eecd6182f3f958b3a0c6472d59a8c230bc98cf381990c15388dcdb7a796c92` | `b4eecd6182f3f958b3a0c6472d59a8c230bc98cf381990c15388dcdb7a796c92` |
| `reviews/structured/20261021T073910Z-chebi-143030-schleiferon-a-review/review.md` | `25c30377cf698d665db01ad769b6d39de22ce2d650877639d3d371a61ff0717d` | `25c30377cf698d665db01ad769b6d39de22ce2d650877639d3d371a61ff0717d` |
| `reviews/structured/20261021T073910Z-chebi-143030-schleiferon-a-review/review.yaml` | `ec1c457deb34f5b2b0ad787fcf63f6e59df177289f7f4168487b06a787ac5566` | `ec1c457deb34f5b2b0ad787fcf63f6e59df177289f7f4168487b06a787ac5566` |
| `reviews/structured/20261021T073925Z-3-phenylbutyric-acid/review.md` | `d2361520f9cf63d7def963e7e4ff5e527970bc8c64feed774b23f773319f5fe2` | `800f36f30b8cbca7e7f272b20918cda623faf309ced40faaac9ef290aaf06ba3` |
| `reviews/structured/20261021T073925Z-3-phenylbutyric-acid/review.yaml` | `1bfc212b12566cb5f1064dd0cc586f91d71a1ca45c2d817e77b212c0039d1e6a` | `9609d43978270e3868b8bfe820cd47a776f7500a2ad7d19d949fc0a2c0e90999` |
| `reviews/structured/20261021T073949Z-chebi-140434-cis-indolyl-vinyl-isonitrile-review/review.md` | `c6923df08bc17fb6dcf2033eee3e84f3502d9a0a04daf8355a30a2008b944f89` | `01bf67d1ccc20dd017ce802622d608d4ee23ba314ba357aa01b8378840389c10` |
| `reviews/structured/20261021T073949Z-chebi-140434-cis-indolyl-vinyl-isonitrile-review/review.yaml` | `6bd0b75636ec5710578e56dc6875b948c0c775518c3f62786bc8890b82230dcf` | `184b68f4a3e3c381b5b2daa051572edd9a6de8c11796c154e826d66190518f59` |

### PR #1169

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T074241Z-3z-ravenic-acid/review.md` | `c04948a99222505518298c3c78db03e56ba9c66a08175b9ac6aacac54f66c935` | `c04948a99222505518298c3c78db03e56ba9c66a08175b9ac6aacac54f66c935` |
| `reviews/structured/20261021T074241Z-3z-ravenic-acid/review.yaml` | `56659ca8c4b544610a034480504d78a00a700b8a4d4b6382fc19cfd58d5bb598` | `56659ca8c4b544610a034480504d78a00a700b8a4d4b6382fc19cfd58d5bb598` |
| `reviews/structured/20261021T074702Z-4-3-4-5-tribromo-1h-pyrrol-2-yl-methyl-phenol/review.md` | `feb2da2e9845a8b3b12ce0aae63cd8142743529453977c902d64af7caeabe160` | `feb2da2e9845a8b3b12ce0aae63cd8142743529453977c902d64af7caeabe160` |
| `reviews/structured/20261021T074702Z-4-3-4-5-tribromo-1h-pyrrol-2-yl-methyl-phenol/review.yaml` | `d0ee2508eff0c9d84a789c39dd78ac2cbe7fc5c62a08679bbf3f5c3962a279f6` | `d0ee2508eff0c9d84a789c39dd78ac2cbe7fc5c62a08679bbf3f5c3962a279f6` |
| `reviews/structured/20261021T074724Z-4-hydroxy-2-oxobutanal/review.md` | `847973c2490b42aea452abf9d0b16e5bd96710bc59fa66712b4d76035bf0713d` | `141dbfcf8d9af58181967abb80fb6bb18d475f6338b340c6f1c8164dc26638a6` |
| `reviews/structured/20261021T074724Z-4-hydroxy-2-oxobutanal/review.yaml` | `700b05e0ae3d8e3a8edb4cdcab15c8423681d87e37803dc566b16f0a7bf3989b` | `4e5d06e8df642336a0495c4ec50a7f599b6d9f6985b5a3b14ec6fab1c016742c` |
| `reviews/structured/20261021T074914Z-4-hydroxycordoin/review.md` | `e7c322fb7eaa157315285297994c29e0c4f9da52f51a8ca13183c964d7495b4b` | `c0f6830cd7a7e933160ecc696a57223c1567614dad1575cc10bb48abcea66d48` |
| `reviews/structured/20261021T074914Z-4-hydroxycordoin/review.yaml` | `7e7d696f804a7666a8167de213c574b84ac6c4cd829699e51a6b01dfbd3ed9f1` | `015d885ff4981632c8f06cae9c5ad08178f415c57cf9a8cafa8f91f8e5ec08a4` |
| `reviews/structured/20261021T074930Z-chebi-78884-4-terpineol-review/review.md` | `0ac8772fec6270fadc96d0b3e4cdf092a36e286551a5c467a9cfd52861664b30` | `0ac8772fec6270fadc96d0b3e4cdf092a36e286551a5c467a9cfd52861664b30` |
| `reviews/structured/20261021T074930Z-chebi-78884-4-terpineol-review/review.yaml` | `fc7d49b4625c49fa2b690322afa5e7d5ec0026a1fa3a9e0838fb56c50ca9155b` | `fc7d49b4625c49fa2b690322afa5e7d5ec0026a1fa3a9e0838fb56c50ca9155b` |
| `reviews/structured/20261021T074947Z-5-6-7-trimethoxycoumarin-review/review.md` | `3ca7dce9d0b9c97d587e31a088ce3b918e4d19f64e8a4e4b726b374f6877e28e` | `3ca7dce9d0b9c97d587e31a088ce3b918e4d19f64e8a4e4b726b374f6877e28e` |
| `reviews/structured/20261021T074947Z-5-6-7-trimethoxycoumarin-review/review.yaml` | `b5d52d5728c695abe008d82b00c065f00a9304eab1c88de71cb8230847aca31c` | `b5d52d5728c695abe008d82b00c065f00a9304eab1c88de71cb8230847aca31c` |
| `reviews/structured/20261021T075334Z-6-8-diprenylgenistein-review/review.md` | `d14c741fb7bef1ad60070a7d01b2c9bdff83bb61e457c8c1c4878b099e13cdc9` | `d14c741fb7bef1ad60070a7d01b2c9bdff83bb61e457c8c1c4878b099e13cdc9` |
| `reviews/structured/20261021T075334Z-6-8-diprenylgenistein-review/review.yaml` | `d8551234c1d0799993472a610930d7e391257d4c8ca982cb03d81df6b04ddd17` | `d8551234c1d0799993472a610930d7e391257d4c8ca982cb03d81df6b04ddd17` |
| `reviews/structured/20261021T075343Z-5-bromo-8-methoxy-1-methyl-beta-carboline/review.md` | `e19ec69012eafbde8e429da795b3c0895c6fc034f2b17ac2b8e879e8eff33b6a` | `e19ec69012eafbde8e429da795b3c0895c6fc034f2b17ac2b8e879e8eff33b6a` |
| `reviews/structured/20261021T075343Z-5-bromo-8-methoxy-1-methyl-beta-carboline/review.yaml` | `39390c97267ea32afcbadd0198ee47d99bdcad484575ced04cb1e07d8a017ad4` | `39390c97267ea32afcbadd0198ee47d99bdcad484575ced04cb1e07d8a017ad4` |
| `reviews/structured/20261021T075738Z-5-chloro-7-iodoquinolin-8-ol/review.md` | `d733fd4e5082911166406f9371c0af4f0c0aba2f789ba44514bb838f65d6fc0b` | `8334c6047d092dcdb19b0ac937bfb612b38cfb7122b07af3e154afcbbef15d75` |
| `reviews/structured/20261021T075738Z-5-chloro-7-iodoquinolin-8-ol/review.yaml` | `ac3289cc48a90b4a573bab369c939d52eb8d0e3672f7def414068a8551b2be32` | `0e5198a434953c513be409d6cb705e6f9cd468c47da35b50cd3758e225ef5ca3` |
| `reviews/structured/20261021T075807Z-aro-3007379-5-episisomicin-review/review.md` | `af35c31e998d143823ff53800553f3b313b705c3ee56cb8d39c34da0e003f214` | `2129aea14a3f84ce3f963585f973fa83b5fd3bc02021f8c475bae6afa1b76a8a` |
| `reviews/structured/20261021T075807Z-aro-3007379-5-episisomicin-review/review.yaml` | `0d761a67059261f562dee75b01de56b4b7743fd3781e93f40df279eb92fc6c53` | `01b9e0e240c10ffbc3f2655e60a64ea0f6db3236c53d5aa1f268ce345b073f67` |

### PR #1170

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T075915Z-5-hydroxy-7-2-4-5-tetramethoxyflavone/review.md` | `4d6ded265e69b5f1403992dd37486ca468fcd23e6f8d5e03cc54edf10cb0ea46` | `4d6ded265e69b5f1403992dd37486ca468fcd23e6f8d5e03cc54edf10cb0ea46` |
| `reviews/structured/20261021T075915Z-5-hydroxy-7-2-4-5-tetramethoxyflavone/review.yaml` | `6a8aa8f20b3226d0e46df560dd607007776213408007fd4bc0bbabd034e54025` | `6a8aa8f20b3226d0e46df560dd607007776213408007fd4bc0bbabd034e54025` |
| `reviews/structured/20261021T075953Z-5-indanol/review.md` | `6ee30b3c5573652615c73fb6b84c20ca18ab2771c1163b44352d9991ab42b2c6` | `6ee30b3c5573652615c73fb6b84c20ca18ab2771c1163b44352d9991ab42b2c6` |
| `reviews/structured/20261021T075953Z-5-indanol/review.yaml` | `f2d9f15bd66166597fbd3b49cb5883f06ede4651821d01c5b09cfcff0e18fe68` | `f2d9f15bd66166597fbd3b49cb5883f06ede4651821d01c5b09cfcff0e18fe68` |
| `reviews/structured/20261021T080138Z-chebi-28281-5-methoxyindole-3-acetic-acid-review/review.md` | `16525f5b458151b80903faa73943782224553e489d5a99dede8442eda27a16a0` | `16525f5b458151b80903faa73943782224553e489d5a99dede8442eda27a16a0` |
| `reviews/structured/20261021T080138Z-chebi-28281-5-methoxyindole-3-acetic-acid-review/review.yaml` | `d5bbf76543813ccc607e0cfd4943b0b655c192d21863c7c697b40283d675f8ff` | `d5bbf76543813ccc607e0cfd4943b0b655c192d21863c7c697b40283d675f8ff` |
| `reviews/structured/20261021T080454Z-chebi-77011-mycaminosyltylonolide-review/review.md` | `839fda1a3580238676e616ddf875bab2e0fdd86fd6162a4b98f0c490dffa28b1` | `839fda1a3580238676e616ddf875bab2e0fdd86fd6162a4b98f0c490dffa28b1` |
| `reviews/structured/20261021T080454Z-chebi-77011-mycaminosyltylonolide-review/review.yaml` | `48271b6db8485f2509ccc7ba091bbc17e4abe26ee12574e8c4d49e25447a09d4` | `48271b6db8485f2509ccc7ba091bbc17e4abe26ee12574e8c4d49e25447a09d4` |
| `reviews/structured/20261021T080658Z-5e-7-oxozeaenol/review.md` | `eadee5a39c0c386002ea6f9b12b0690b4724b70e1abb667665f8fbf92806c0ea` | `f1220c38dca18cfe11db995bf8440a67195158b8271e1c5d8b1903016185f45d` |
| `reviews/structured/20261021T080658Z-5e-7-oxozeaenol/review.yaml` | `9762a213357a41c407cf907b533130debd5ce0c678e887908ee110608253d68d` | `1f93bea4e93497700fc521daf3a5c58f13dfd1fb0b9720b02f946e7699156677` |
| `reviews/structured/20261021T080729Z-5z-7-oxozeaenol/review.md` | `c32f628f2ff46aac1dd7534078b27d68861a873953167428a0b319442219ddfe` | `c32f628f2ff46aac1dd7534078b27d68861a873953167428a0b319442219ddfe` |
| `reviews/structured/20261021T080729Z-5z-7-oxozeaenol/review.yaml` | `305ab9fea2898f8267c0e189993b3495e1bf1d4d3133671739c7e5e711874c7b` | `305ab9fea2898f8267c0e189993b3495e1bf1d4d3133671739c7e5e711874c7b` |
| `reviews/structured/20261021T080805Z-5alpha-cholesta-24-en-diol-23-one/review.md` | `09108977c75b36b202da2e4b02eacfb837128178114a97272605d19abf536976` | `09108977c75b36b202da2e4b02eacfb837128178114a97272605d19abf536976` |
| `reviews/structured/20261021T080805Z-5alpha-cholesta-24-en-diol-23-one/review.yaml` | `2154dea229346b9b1aa4f6d6ff2ef199d3975b3f163bf7f246a8b9092e51f425` | `2154dea229346b9b1aa4f6d6ff2ef199d3975b3f163bf7f246a8b9092e51f425` |
| `reviews/structured/20261021T081015Z-5alpha-cholesta-9-11-en-diol/review.md` | `e6e6d2c6b24cacc9fb749ca235c4402e529b2dd212d2abcedb21898153c4f381` | `e6e6d2c6b24cacc9fb749ca235c4402e529b2dd212d2abcedb21898153c4f381` |
| `reviews/structured/20261021T081015Z-5alpha-cholesta-9-11-en-diol/review.yaml` | `b07401e661eab6fd4364204136c8bdb78d6130407a6028d60395927c222f6e8d` | `b07401e661eab6fd4364204136c8bdb78d6130407a6028d60395927c222f6e8d` |
| `reviews/structured/20261021T081031Z-6-8-diprenylnaringenin-review/review.md` | `c95fa4c37251cebeda681b392e946c8559102a5e93cbce37b8b2c689f75df838` | `c95fa4c37251cebeda681b392e946c8559102a5e93cbce37b8b2c689f75df838` |
| `reviews/structured/20261021T081031Z-6-8-diprenylnaringenin-review/review.yaml` | `0ae557856e2835541607c3adbedea8a4aa317308cacc63831fe7dcc1252dae62` | `0ae557856e2835541607c3adbedea8a4aa317308cacc63831fe7dcc1252dae62` |
| `reviews/structured/20261021T081108Z-6-diazo-5-oxo-l-norleucine-review/review.md` | `a972f5f0164391c9966535d152860d04e9736e73ffb3953653b432f406cb64fe` | `ab8e54229334cf4d1ff19a15741094d4ccdcf6a04e2ba6c72705c554a03eaa05` |
| `reviews/structured/20261021T081108Z-6-diazo-5-oxo-l-norleucine-review/review.yaml` | `982d6f6a8ac34ac9da730f105d6844c375b949b06735df64e011f2dd9d77c3f2` | `044a909f5777c1342cec00bddbf8c6d9feb6889f4a7f77ff41e8f8f5b70cea32` |

### PR #1171

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T081345Z-chebi-195240-6-methoxy-2-benzoxazolinone-review/review.md` | `de7f56a98142a4b383a7d02b1c52c47beb657d85f88526aa625c4b8f4cc7464e` | `de7f56a98142a4b383a7d02b1c52c47beb657d85f88526aa625c4b8f4cc7464e` |
| `reviews/structured/20261021T081345Z-chebi-195240-6-methoxy-2-benzoxazolinone-review/review.yaml` | `1f945445731f0cbf708a1747af459679e0a2827161a05b50e6a28d54beebc7fa` | `1f945445731f0cbf708a1747af459679e0a2827161a05b50e6a28d54beebc7fa` |
| `reviews/structured/20261021T081645Z-6-n-ethylnetilmicin-review/review.md` | `787cd3d6ce9260ca2ccdf7344ad1bb9efdf606657266e42f730c5957ae2a0fe3` | `714cb316779013cb9f239919b796785d84e54c4eb1380e362a63cae3e0bac1b9` |
| `reviews/structured/20261021T081645Z-6-n-ethylnetilmicin-review/review.yaml` | `01871035df55b37c28912d449d56e2e201ff6e521a7e1e93092cc92ec4727f06` | `820bf661b878ec7beb49bf8bc4f43dbb5d7bcea8873886ec1fc05528d64b87f7` |
| `reviews/structured/20261021T081921Z-6-tuliposide-b/review.md` | `4485a9dc1357a74c92d14b67de2028556589dcda5106b74ea5ef5f454f5c9b46` | `eb10842ca3c5586fe016a515125a4b4b3a15b3309dd08d78ab445c1f47ac7b8d` |
| `reviews/structured/20261021T081921Z-6-tuliposide-b/review.yaml` | `53b60dfd1c8173e56d50f3317e3d74864831d85c5f8bb568a6d3018e4d63a4c5` | `a5a16c7c1ffc5697e11b70f164c3d57d00207560e7ba97e5d5727392e34c0f30` |
| `reviews/structured/20261021T081940Z-6alpha-malonyloxymanoyl-oxide/review.md` | `848f915e08fb46ee0f4a921c9c2225f09e3ba392ed1f3854d94c55cf4cd9cbaf` | `848f915e08fb46ee0f4a921c9c2225f09e3ba392ed1f3854d94c55cf4cd9cbaf` |
| `reviews/structured/20261021T081940Z-6alpha-malonyloxymanoyl-oxide/review.yaml` | `24a1263edd19daaee279b995f6849385886759d68a127e00eaaa4f031cb24144` | `24a1263edd19daaee279b995f6849385886759d68a127e00eaaa4f031cb24144` |
| `reviews/structured/20261021T082009Z-nordammara-diacetoxy-hydroxy-acid/review.md` | `030225d8ef502eaa730bb3a27418c263156ccb33ba77a19dbbdd3a76abacb2b4` | `030225d8ef502eaa730bb3a27418c263156ccb33ba77a19dbbdd3a76abacb2b4` |
| `reviews/structured/20261021T082009Z-nordammara-diacetoxy-hydroxy-acid/review.yaml` | `e668619ac2801bc96db94071f3cf4bc6b7dfb78b98d2ed06e1e29e7b5f46a19b` | `e668619ac2801bc96db94071f3cf4bc6b7dfb78b98d2ed06e1e29e7b5f46a19b` |
| `reviews/structured/20261021T082141Z-tosufloxacin-nonspecific-neutral/review.md` | `2b7084a074eee937c43a03089c732c7edc2d346addd6acb99accc6a2a653dc8b` | `18c4a14597539afb4016fb5cf78aeb01616d59b5a4f63a0d3a961ae09f359b9f` |
| `reviews/structured/20261021T082141Z-tosufloxacin-nonspecific-neutral/review.yaml` | `9a33da3b766a9577bd229ca49e8a878a593889d6805c7d8e9d23026a7cf0e507` | `6c51d4d5fcbca74c140de476f1c55ce8ee7f76c85ade9b2355aa9078cae7efe8` |
| `reviews/structured/20261021T082202Z-7-aminocholesterol-review/review.md` | `7790839e8f7b2233cff6cc2c29cd0628cf95fd220cc92fd9269a8573bf6267a1` | `7790839e8f7b2233cff6cc2c29cd0628cf95fd220cc92fd9269a8573bf6267a1` |
| `reviews/structured/20261021T082202Z-7-aminocholesterol-review/review.yaml` | `a5700e37323035b1ad1d4b27bb0639d0fb2d52ee545e6713839f83519c810ffb` | `a5700e37323035b1ad1d4b27bb0639d0fb2d52ee545e6713839f83519c810ffb` |
| `reviews/structured/20261021T082248Z-7-epiclusianone-review/review.md` | `3d058f2422b28ba4e230a1c8b50b33cbbfa0487c8eda60381ec07931fe7f658c` | `3d058f2422b28ba4e230a1c8b50b33cbbfa0487c8eda60381ec07931fe7f658c` |
| `reviews/structured/20261021T082248Z-7-epiclusianone-review/review.yaml` | `380e684d0dceab9822a29e1d5559f066ec08a759a12f1b32139eab6843f81950` | `380e684d0dceab9822a29e1d5559f066ec08a759a12f1b32139eab6843f81950` |
| `reviews/structured/20261021T082312Z-chebi-66030-benzothiazinone-review/review.md` | `203f3bcfd1e2640e753ec75cf969cd4e701299a241ebd03931cf5eb433a5945c` | `203f3bcfd1e2640e753ec75cf969cd4e701299a241ebd03931cf5eb433a5945c` |
| `reviews/structured/20261021T082312Z-chebi-66030-benzothiazinone-review/review.yaml` | `75853268cb11701f4bff1ce791f4c6c55793ee1f6fcc232aa9741fbd99b07b6f` | `75853268cb11701f4bff1ce791f4c6c55793ee1f6fcc232aa9741fbd99b07b6f` |
| `reviews/structured/20261021T082345Z-9-fluoro-5-methyl-pyridoquinoline-acid/review.md` | `32227a82d3ff4ae9a6f39f62d6440da470dff4f7208e340ceb6a784bba0a2940` | `2769c750d6f2a0cffafb60e1976363505d60cce7115469688ef05f469177aeb7` |
| `reviews/structured/20261021T082345Z-9-fluoro-5-methyl-pyridoquinoline-acid/review.yaml` | `60573902e488165a0e9f46f90cb3f0f20e7f0a9bf5c42f1b14ff00c52999f870` | `eca3cd6c9243ad1682c8210ecb7d544ffeb88dfd2545b42f95ea7d08a1e29da7` |

### PR #1173

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T084555Z-albicidin-review/review.md` | `6037898691634863d3af1cedf070ce00e82f7c4966406783b51e7ae2e68af5b3` | `6037898691634863d3af1cedf070ce00e82f7c4966406783b51e7ae2e68af5b3` |
| `reviews/structured/20261021T084555Z-albicidin-review/review.yaml` | `a3dd2a24936b14f78da19206ef922631f67f1149d59e6ff7a17fd6b5f66842c9` | `a3dd2a24936b14f78da19206ef922631f67f1149d59e6ff7a17fd6b5f66842c9` |
| `reviews/structured/20261021T084612Z-albomycin-delta1/review.md` | `79bb5c33b95dd98c7197b9fe9eb927ee32cfc9b0fdde0c2e0cfcd71874977ce4` | `df6987134ea422c174732e1555d1702938b99d529fc5b431decc530402abab22` |
| `reviews/structured/20261021T084612Z-albomycin-delta1/review.yaml` | `5b7c76df28ed827587c52f52afd5ace365ef5b8d04912e1f4ada2cb2e0fbae18` | `8efedf38bcd94fb6d8a18651399471216c098c7cbb11f1aeabb9e8b019571546` |
| `reviews/structured/20261021T084617Z-albomycin-delta2/review.md` | `e803f46c08c268a7c2b35a465d81f3ec8ac34e561901ef4ddd5c23de9b8efbe2` | `e803f46c08c268a7c2b35a465d81f3ec8ac34e561901ef4ddd5c23de9b8efbe2` |
| `reviews/structured/20261021T084617Z-albomycin-delta2/review.yaml` | `78522ac36e5670b27820591bfcaf4c7b5af894ec63a35e1f9eb5c07585cf513a` | `78522ac36e5670b27820591bfcaf4c7b5af894ec63a35e1f9eb5c07585cf513a` |
| `reviews/structured/20261021T084623Z-albomycin-epsilon/review.md` | `fe08c121405316de14cb2a99602137000f836735eb0a10f664503c17f714d1de` | `fe08c121405316de14cb2a99602137000f836735eb0a10f664503c17f714d1de` |
| `reviews/structured/20261021T084623Z-albomycin-epsilon/review.yaml` | `6ba11586e34d51b51cf17c7d220292d3c386d9ffae90cffc844a7e4f0c65a502` | `6ba11586e34d51b51cf17c7d220292d3c386d9ffae90cffc844a7e4f0c65a502` |
| `reviews/structured/20261021T084647Z-alexidine/review.md` | `adee49d3b4a54a323918b9e9f9910aa69b21533a552c20785f485be53e74bf24` | `adee49d3b4a54a323918b9e9f9910aa69b21533a552c20785f485be53e74bf24` |
| `reviews/structured/20261021T084647Z-alexidine/review.yaml` | `cef4e190db8e98b7421ad9d3edb276f95a817b874464651f7bd6e41635121ebb` | `cef4e190db8e98b7421ad9d3edb276f95a817b874464651f7bd6e41635121ebb` |
| `reviews/structured/20261021T084656Z-allicin/review.md` | `27d4966d3a688949dd65d53d3e6bbf7727fdb2841bf39f82585a98eb30ad0fd2` | `439b2f94a1f54a46b6f397f14a41d43d98ccd0a1a428b67b9587d4b1ffd0d2f2` |
| `reviews/structured/20261021T084656Z-allicin/review.yaml` | `6a62b328d72645f20f5e5c0504cbd5a1412b605550f869e08b9a81d792cf71d6` | `bc71d3cc1035b7ed3f567385123c43d2fab60fd272438691863a78a2d22b75f5` |
| `reviews/structured/20261021T084751Z-allyl-alcohol-review/review.md` | `ad033abd21b649daed908196bdafefb363bfeee54dc10a7e5e2fd5ec4c62f163` | `ad033abd21b649daed908196bdafefb363bfeee54dc10a7e5e2fd5ec4c62f163` |
| `reviews/structured/20261021T084751Z-allyl-alcohol-review/review.yaml` | `a40dc7012386c2f9fe3d352b985ebfb3d6a4d53b3a09b3bebfd7e368ab1ffc8e` | `a40dc7012386c2f9fe3d352b985ebfb3d6a4d53b3a09b3bebfd7e368ab1ffc8e` |
| `reviews/structured/20261021T084757Z-althiomycin-review/review.md` | `59608c9ecf1f0cdcb2ddc03c69143e61c99fe864733eea71fc254a063b59de3b` | `67534f4e3d9640e620df79fa76745d04dd87d7ee756508672ec7fd7a90af297a` |
| `reviews/structured/20261021T084757Z-althiomycin-review/review.yaml` | `b74753c6b521cb2e2c04cbc9e2705b93f3060eaa8eebd7d701f6a95fd452fe87` | `5b306b0ec3a1510fedc50e0ce656d67ca560725f4510f525395a7fd79fef6135` |
| `reviews/structured/20261021T084934Z-ambiguine-h-review/review.md` | `55c9c0a420667782014f7097126cf5e938e7d895c6a9e7aa71907e655e649bdc` | `55c9c0a420667782014f7097126cf5e938e7d895c6a9e7aa71907e655e649bdc` |
| `reviews/structured/20261021T084934Z-ambiguine-h-review/review.yaml` | `179c77a57fd5b98e54d4fc45363e72a4e48e946f47150750546f02206d87384f` | `179c77a57fd5b98e54d4fc45363e72a4e48e946f47150750546f02206d87384f` |
| `reviews/structured/20261021T084940Z-ambiguine-i-review/review.md` | `c9ff7c53fbea7f64979169a86b7c565dd5822d35567903f6429ca4cf0f3626f0` | `c9ff7c53fbea7f64979169a86b7c565dd5822d35567903f6429ca4cf0f3626f0` |
| `reviews/structured/20261021T084940Z-ambiguine-i-review/review.yaml` | `0153797e5a19e086924be73faaa52997cde1332f698f1eb4c1d6ca159265c9da` | `0153797e5a19e086924be73faaa52997cde1332f698f1eb4c1d6ca159265c9da` |

### PR #1178

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T095321Z-azamulin-review/review.md` | `a63fcd8224b64bb4b0bf89acfdab54c3c5182f4d53795cfc259ab8bea5af9edd` | `a63fcd8224b64bb4b0bf89acfdab54c3c5182f4d53795cfc259ab8bea5af9edd` |
| `reviews/structured/20261021T095321Z-azamulin-review/review.yaml` | `4ea61ef5c56d48e724d2d878a62511e10ed3c456e7fee598de6f0018604b5694` | `4ea61ef5c56d48e724d2d878a62511e10ed3c456e7fee598de6f0018604b5694` |
| `reviews/structured/20261021T095328Z-azidamfenicol-review/review.md` | `02a532542f4584c4bcc0c99f433fb61bb4b7ee2438eb6506cb21920547835c60` | `02a532542f4584c4bcc0c99f433fb61bb4b7ee2438eb6506cb21920547835c60` |
| `reviews/structured/20261021T095328Z-azidamfenicol-review/review.yaml` | `1ddb92ca50d8cc2e006757c2aecec539ea23897742805aabffbf5f5908f6542d` | `1ddb92ca50d8cc2e006757c2aecec539ea23897742805aabffbf5f5908f6542d` |
| `reviews/structured/20261021T095334Z-azidocillin-review/review.md` | `056bc74d03377c72110587f13f28a156ab10d26a46ab4b59ab779419ef49cc14` | `056bc74d03377c72110587f13f28a156ab10d26a46ab4b59ab779419ef49cc14` |
| `reviews/structured/20261021T095334Z-azidocillin-review/review.yaml` | `4e8c25d5b9200536ccbe0b182d93ab82c649814d50a64b52948abdf2b5be1fe2` | `4e8c25d5b9200536ccbe0b182d93ab82c649814d50a64b52948abdf2b5be1fe2` |
| `reviews/structured/20261021T095859Z-azithromycin/review.md` | `d4df264039f6e4d88cd552f520416e639df4bc166c724e9c7fabee7e6687c664` | `c292dae4231a4d7bb5bc71441e94cf8f1dec22163f8dda6806f0d7883a916e3a` |
| `reviews/structured/20261021T095859Z-azithromycin/review.yaml` | `2a6d98df78d168c341ab4cd2f94f00bf8af9bcb7b72cd72e4ea79ae2ea742805` | `a99e2944e66a51be2e26272701cb56bd4ce2fcda05c6584c7dbf934673f19e75` |
| `reviews/structured/20261021T100459Z-azlocillin/review.md` | `669e498dfb774882d2ad88a7eb72eb1d07e2487af57ae74aaa6fb1f4573ccac1` | `3057b53e3d87507acdcfcfaf8060e11c5c189a9c50bdcfb34d721093b573c7c8` |
| `reviews/structured/20261021T100459Z-azlocillin/review.yaml` | `3bf21a849b911f8e12fd61dbfee4688148a92f21b7f9a31f32b81314e005f59c` | `b6ceae3aa2a440751c2fff67f8118bd9ead5e9e0f4632d2b64a15cc30c97005a` |
| `reviews/structured/20261021T100507Z-aztreonam-review/review.md` | `9c3bae3e6797bfc34a26cae55bca20d9471b9bd0655a63b97ced08a966df9095` | `74fe6c9c5d6aad3ec1227055e38aca0ffb53289392277ffed362c3e98296b07c` |
| `reviews/structured/20261021T100507Z-aztreonam-review/review.yaml` | `be4677a52292fb70abe2bce8d822bbfda27273d7f2d8b2b8e86c9febc73dce7d` | `f6034bf104eb5a3ccdc202e3d54f4162f09db8a51ba43e9dc2697150da9a5cdd` |
| `reviews/structured/20261021T100514Z-bacillaene-review/review.md` | `d5edba73f78dbd994ac09eac556e8dc85e5e64a671429f2e4548b1d5d8efe938` | `ee112e5d833686cefdb92743230e0058d44db3e96d54351de0868996cb1c8637` |
| `reviews/structured/20261021T100514Z-bacillaene-review/review.yaml` | `d1646a744105ec0730651fcfe1ae34f0b91697b61440c4446bc32fea2aa210a8` | `447cc1f4bd7d716d2faaf12f615be1c3883bb16ac9181ee99c9550bb1fc48d22` |
| `reviews/structured/20261021T100520Z-bacilysocin/review.md` | `e2c1102fc7d89cdc47218c2110970438cd32ee83f5f1b7d59ee0e0e5573f0f17` | `e2c1102fc7d89cdc47218c2110970438cd32ee83f5f1b7d59ee0e0e5573f0f17` |
| `reviews/structured/20261021T100520Z-bacilysocin/review.yaml` | `f90f693e4b777763ce1e78a8a4c278d23baf8db9fb7b8e11ee532f712d2dd51d` | `f90f693e4b777763ce1e78a8a4c278d23baf8db9fb7b8e11ee532f712d2dd51d` |
| `reviews/structured/20261021T100525Z-bacitracin-a/review.md` | `cbc71812968366346c54d2d2ed193fdfc02495ba72000522ff1f8cac6ece83a9` | `cbc71812968366346c54d2d2ed193fdfc02495ba72000522ff1f8cac6ece83a9` |
| `reviews/structured/20261021T100525Z-bacitracin-a/review.yaml` | `da8c6dc8441cba23c36df6c4c7d6d48ef6bf369c06c93a982d079db88ea6991c` | `da8c6dc8441cba23c36df6c4c7d6d48ef6bf369c06c93a982d079db88ea6991c` |
| `reviews/structured/20261021T100536Z-bacitracin-b/review.md` | `3fd6d60528929948935ca387de5fa2fb3a2d708c737ab836972195bb8472cca1` | `3fd6d60528929948935ca387de5fa2fb3a2d708c737ab836972195bb8472cca1` |
| `reviews/structured/20261021T100536Z-bacitracin-b/review.yaml` | `71b6285d382fd507d08cd74a0f9db09b2be34d1e37040dfe72052d52a3260098` | `71b6285d382fd507d08cd74a0f9db09b2be34d1e37040dfe72052d52a3260098` |

### PR #1180

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T102007Z-benzalkonium-chloride/review.md` | `46eaf0accccea211e1a16eae776b74b71390394f6fe870f496bab9590a95345a` | `46eaf0accccea211e1a16eae776b74b71390394f6fe870f496bab9590a95345a` |
| `reviews/structured/20261021T102007Z-benzalkonium-chloride/review.yaml` | `6457d28329933c13d935a1f1876c5d498c339c5b33cc553f516cd63617a008bb` | `6457d28329933c13d935a1f1876c5d498c339c5b33cc553f516cd63617a008bb` |
| `reviews/structured/20261021T102326Z-benzethonium-chloride/review.md` | `cdedf6936146003158b1bb53b797dffde59c36370131336608f11f4944407bad` | `cdedf6936146003158b1bb53b797dffde59c36370131336608f11f4944407bad` |
| `reviews/structured/20261021T102326Z-benzethonium-chloride/review.yaml` | `db03faa9aeb311e9f2e56e7b73786be469ee200e12dd5f394ce5bc90b88aca7f` | `db03faa9aeb311e9f2e56e7b73786be469ee200e12dd5f394ce5bc90b88aca7f` |
| `reviews/structured/20261021T102333Z-benzyl-isothiocyanate-review/review.md` | `1b2608837e2ad64113913a0a73a164f1f73e0fcae0c5f5364c844a16c819ca04` | `1b2608837e2ad64113913a0a73a164f1f73e0fcae0c5f5364c844a16c819ca04` |
| `reviews/structured/20261021T102333Z-benzyl-isothiocyanate-review/review.yaml` | `b2289df7634a14e3e1b89790892be3ef827aba9d8307e2d7975c288107e076ea` | `b2289df7634a14e3e1b89790892be3ef827aba9d8307e2d7975c288107e076ea` |
| `reviews/structured/20261021T102341Z-benzylpenicillin-review/review.md` | `694600a2ec038305cd719cdab86db513d48c48b83eea612d7726c4ce26f7a383` | `5e92611a5b028273c46a6e64a3dddc1cf03d1ef806f0791c44c783a0b4b96d23` |
| `reviews/structured/20261021T102341Z-benzylpenicillin-review/review.yaml` | `cdafbd3bfca98d0b311ff1050447b57afd91d7ca6040136e7c77c60a6521e2dc` | `a55bd1b79aee2eaeba3aae47c9d3cceeec5ab73613dd26ce76d72ed02ff6297a` |
| `reviews/structured/20261021T102347Z-biapenem-review/review.md` | `78ada7c1cc44478746073a0cc1978763cdf33e23dd53d6000181916c51caf315` | `43ad3f097a03ec8553eee7a6772377bc9ada4768652f42eb609797f940822a4c` |
| `reviews/structured/20261021T102347Z-biapenem-review/review.yaml` | `1767e82cdc4086ed053b185c15828ac03a440a3d589cbe810e9df36c6b9fbc5a` | `4730a986c125fbc31cea81df9181deddb55be1d56f2d9e4617296b029da4d3dc` |
| `reviews/structured/20261021T102353Z-bicozamycin-review/review.md` | `995df6f01dd7286cd9539b0d2d67b93cc8d0aea8fd18bdbb2f1f7a6e2513b574` | `34777d602ba80349898187a4caab2863ae6329a7d0a88c961f7df688102b2574` |
| `reviews/structured/20261021T102353Z-bicozamycin-review/review.yaml` | `ea47eeaef9be5dc910aa713e8bb0dbdee2bc330c38c0f913d0ee1fb115cf2e1b` | `3e3e04255498a4a746c01d1faad8839385e3ab63c587ab836239c9e4993de9ab` |
| `reviews/structured/20261021T102359Z-bikaverin-review/review.md` | `1555d923efd3e92374be50aefc3571107d47769fd1f01718245f2b20a5c3f300` | `1555d923efd3e92374be50aefc3571107d47769fd1f01718245f2b20a5c3f300` |
| `reviews/structured/20261021T102359Z-bikaverin-review/review.yaml` | `ba0fc76f8266e477167c4849519b8fa21ba601c807e8f1e40e4bfafa78880c95` | `ba0fc76f8266e477167c4849519b8fa21ba601c807e8f1e40e4bfafa78880c95` |
| `reviews/structured/20261021T102409Z-bleomycin-a2/review.md` | `4849818d8c718302c6776907de07ee76d0af588e17cd3c9d0c4da9b5d1118925` | `4849818d8c718302c6776907de07ee76d0af588e17cd3c9d0c4da9b5d1118925` |
| `reviews/structured/20261021T102409Z-bleomycin-a2/review.yaml` | `87135a67b4d7967af40b5e8a5dc9ce9141cb73cf0db4a532cd1a7b744b5d0531` | `87135a67b4d7967af40b5e8a5dc9ce9141cb73cf0db4a532cd1a7b744b5d0531` |
| `reviews/structured/20261021T102415Z-bleomycin-b2/review.md` | `58f4741a97e09290cbb5cb0952dd3ba2ef83a0301853c4f57a3b58a9c3b527c4` | `58f4741a97e09290cbb5cb0952dd3ba2ef83a0301853c4f57a3b58a9c3b527c4` |
| `reviews/structured/20261021T102415Z-bleomycin-b2/review.yaml` | `3b8f5c25e69472f50b570084d58ea918c61277385056d99cbe20f78b569e2ea7` | `3b8f5c25e69472f50b570084d58ea918c61277385056d99cbe20f78b569e2ea7` |
| `reviews/structured/20261021T102422Z-bleomycin/review.md` | `d67d61ab1d603a8a401a1af4b3a383f0ab665b554ac390e303b6d1fbee72048e` | `d67d61ab1d603a8a401a1af4b3a383f0ab665b554ac390e303b6d1fbee72048e` |
| `reviews/structured/20261021T102422Z-bleomycin/review.yaml` | `8c68cf6cd5265f3b3b41196eaf930082bdacbb9784ef94c137aa0bf3a8526145` | `8c68cf6cd5265f3b3b41196eaf930082bdacbb9784ef94c137aa0bf3a8526145` |

### PR #1182

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T103143Z-brodimoprim-review/review.md` | `15d7e55cc81fabfca3ce935c079f60c6bacb3faa2abfff618a5087d915535004` | `b26a238a1969b0c52fb046120402e72c058f8b2638886a6e91225b7077cabee4` |
| `reviews/structured/20261021T103143Z-brodimoprim-review/review.yaml` | `db1d857edbc8b244067cc13ab0489c075edd97ce127a662882503ac1cfc265b9` | `b88aae1fff13ba58a71b9859ac5f6a450fd57cc0b7ed6fc6ecb9842a942b1743` |
| `reviews/structured/20261021T103150Z-bromodeoxytopsentin/review.md` | `0b8793b762962c2453f9edd2246444c6a81a5afd0a399a5ccf84e931842f9722` | `1f66867adb1a6f5f0cfebf49838c5c03145a45de4a4ed2a3f0cdc51c5dcde00e` |
| `reviews/structured/20261021T103150Z-bromodeoxytopsentin/review.yaml` | `61884e2b1bae95aaa7928fc6f95fc1aea03d4eecef654624740c40f39e0ae756` | `0171e8f9973f854abb4d8895d347bf14a691ec47c0a751c42b4c91fb91d8324d` |
| `reviews/structured/20261021T103157Z-bromophycolide-a/review.md` | `866609111fa02a3fe2ace427b5fca9b02b47c8d5ab0111177272df4f0fd5e836` | `866609111fa02a3fe2ace427b5fca9b02b47c8d5ab0111177272df4f0fd5e836` |
| `reviews/structured/20261021T103157Z-bromophycolide-a/review.yaml` | `3ccd770bc091f7bec77505d6db7425487dbf2527f4b89dae4f30e2aafb76b180` | `3ccd770bc091f7bec77505d6db7425487dbf2527f4b89dae4f30e2aafb76b180` |
| `reviews/structured/20261021T103201Z-butirosin-review/review.md` | `853230ad425ed98e654514384a4d2b2e99c587b0cc5fcb81595c0c1eeecbaf3f` | `5d9dcec53e59577e8ca8e98b59cc730da152ced5b47799d2946b2682f28642d8` |
| `reviews/structured/20261021T103201Z-butirosin-review/review.yaml` | `ed57939945ca6d256cad16c7e9acede86f96494aa42ff446d75c0220d56be6da` | `70df54c0137fb3de3e4b6299be12b326a88100459b2a76ce4e414dcf6b62d84c` |
| `reviews/structured/20261021T103515Z-butremycin/review.md` | `e54f289e398d361143b523ac009d3539c460151239252c700bfcc37a3406fc2d` | `e54f289e398d361143b523ac009d3539c460151239252c700bfcc37a3406fc2d` |
| `reviews/structured/20261021T103515Z-butremycin/review.yaml` | `822245209da240fbba28b9140ddf5d0a37265fc70b438e50b64200f5ba232a31` | `822245209da240fbba28b9140ddf5d0a37265fc70b438e50b64200f5ba232a31` |
| `reviews/structured/20261021T103531Z-cadaside-a-review/review.md` | `7e6b21c5d3e5071566a3b053cdd0877e725cca763273186e07c6a12ccec79f75` | `7e6b21c5d3e5071566a3b053cdd0877e725cca763273186e07c6a12ccec79f75` |
| `reviews/structured/20261021T103531Z-cadaside-a-review/review.yaml` | `5cb298c7ad32b72e60268da2896c7da4db2ff6584f8317898c68e89db5ed3fb9` | `5cb298c7ad32b72e60268da2896c7da4db2ff6584f8317898c68e89db5ed3fb9` |
| `reviews/structured/20261021T103545Z-cadaside-b-review/review.md` | `2f0cc2bcaae3918517243eaa50771ab8e0d8d37ef32f842cacfd3e979ad681a2` | `2f0cc2bcaae3918517243eaa50771ab8e0d8d37ef32f842cacfd3e979ad681a2` |
| `reviews/structured/20261021T103545Z-cadaside-b-review/review.yaml` | `1080a8c44087e8b45594eb63bfc05d4224041c1d510db4fc086483e0608b51fd` | `1080a8c44087e8b45594eb63bfc05d4224041c1d510db4fc086483e0608b51fd` |
| `reviews/structured/20261021T103611Z-calcimycin-review/review.md` | `ed928f37b7a68ff94b8421cbb519321544162105576a5d73344e2476ab72fe4b` | `ed928f37b7a68ff94b8421cbb519321544162105576a5d73344e2476ab72fe4b` |
| `reviews/structured/20261021T103611Z-calcimycin-review/review.yaml` | `18eae557b5825a04d569078c519656603d9ce4f5611241745464d476515f3848` | `18eae557b5825a04d569078c519656603d9ce4f5611241745464d476515f3848` |
| `reviews/structured/20261021T103625Z-callophycoic-acid-a/review.md` | `4424759b3e37d6ae15e3c51ce95233661357d50f2cad437e10b54b7b1f7a7760` | `4424759b3e37d6ae15e3c51ce95233661357d50f2cad437e10b54b7b1f7a7760` |
| `reviews/structured/20261021T103625Z-callophycoic-acid-a/review.yaml` | `29ff7d85d3c1ac5b01e5be6c25117bf9788f174a861d527abe7a419e7b96e697` | `29ff7d85d3c1ac5b01e5be6c25117bf9788f174a861d527abe7a419e7b96e697` |
| `reviews/structured/20261021T103640Z-callophycoic-acid-b/review.md` | `53051f92a40f7c5e289764ee532d64646c81ff02348286dc0324971b40de926c` | `53051f92a40f7c5e289764ee532d64646c81ff02348286dc0324971b40de926c` |
| `reviews/structured/20261021T103640Z-callophycoic-acid-b/review.yaml` | `ef1ccfc75fb610cb036eb6f9b4c2278b8ead8cbcb4b2c1c53b8ed8ad889b1ce6` | `ef1ccfc75fb610cb036eb6f9b4c2278b8ead8cbcb4b2c1c53b8ed8ad889b1ce6` |

### PR #1186

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T110855Z-cefamandole/review.md` | `8d8fdb573ac54bef1a079ab0c7dc5936656201bfbba513e4df535d56a4a0115e` | `8320b6087302ad2fee75de1a63a121229251d1a95fc0a9a06269c2340f5bb2aa` |
| `reviews/structured/20261021T110855Z-cefamandole/review.yaml` | `4fb27d20a029aed4167ad9c56223a542ce41cc4f7c131f2e7a68696a39d3ecfa` | `e8d0c6562a3483dbdafb9c59e5c300a48c74529e4a1dd9f627eba3d0b00e71de` |
| `reviews/structured/20261021T111053Z-cefatrizine/review.md` | `45edbd8f204a4e51a4627f851fe880fb43d75235837b42c9602f703816846a41` | `1a56075bccf5237280e5d719f42d40a8d9946676b1673a3a6552b23c75f8cdf6` |
| `reviews/structured/20261021T111053Z-cefatrizine/review.yaml` | `c3f8009d604546dba6cbac2a6eb085ee5f54414fee6366817264dd0f87c20c23` | `4933142d36d71a72733c28b287059e2daaac91eca477198d7c39ee02b2bf2cb6` |
| `reviews/structured/20261021T111112Z-cefazedone/review.md` | `df22f98e43ee512eec2a7e7d74a81ed742754d995c70d8f4b758c17b1f07eacd` | `df22f98e43ee512eec2a7e7d74a81ed742754d995c70d8f4b758c17b1f07eacd` |
| `reviews/structured/20261021T111112Z-cefazedone/review.yaml` | `f02a2a0ca828c5e9745fbedb3f9b427de370fc6fbf0d90c9de412503f4d61b4b` | `f02a2a0ca828c5e9745fbedb3f9b427de370fc6fbf0d90c9de412503f4d61b4b` |
| `reviews/structured/20261021T111425Z-cefazolin/review.md` | `95262bfacafee592ec6f19320b7e3c303c8dcf67b011a2afde6fdc97ff556d6e` | `95262bfacafee592ec6f19320b7e3c303c8dcf67b011a2afde6fdc97ff556d6e` |
| `reviews/structured/20261021T111425Z-cefazolin/review.yaml` | `d5157119302dcc1344d8560e373cd7f1522b6dc1b813f09c42876b48f950a2ca` | `d5157119302dcc1344d8560e373cd7f1522b6dc1b813f09c42876b48f950a2ca` |
| `reviews/structured/20261021T111817Z-cefbuperazone-review/review.md` | `9b8fb3c1f73ce5b2996517a71cb703ab69b7814f81246c0eaee5ddab512146c4` | `9b8fb3c1f73ce5b2996517a71cb703ab69b7814f81246c0eaee5ddab512146c4` |
| `reviews/structured/20261021T111817Z-cefbuperazone-review/review.yaml` | `e8aab3c268da719e2432e269bfb7828b36c3cde34b5cfec5ebb799a4ea042827` | `e8aab3c268da719e2432e269bfb7828b36c3cde34b5cfec5ebb799a4ea042827` |
| `reviews/structured/20261021T111833Z-cefcapene-review/review.md` | `c7b847d081625ef81c5ba5151c8b13234a13c487443bb5a3ac83c4ba6c38cb4c` | `c7b847d081625ef81c5ba5151c8b13234a13c487443bb5a3ac83c4ba6c38cb4c` |
| `reviews/structured/20261021T111833Z-cefcapene-review/review.yaml` | `8835b3b04757e5b6209c14c75e94d0288cd960b73a08c99b3f23af61f118f5da` | `8835b3b04757e5b6209c14c75e94d0288cd960b73a08c99b3f23af61f118f5da` |
| `reviews/structured/20261021T111921Z-cefdaloxime-review/review.md` | `bcdae3158b73e5c2feaf78445499bcd67d5e6805ce98ca12e64ea882805cdaf9` | `bcdae3158b73e5c2feaf78445499bcd67d5e6805ce98ca12e64ea882805cdaf9` |
| `reviews/structured/20261021T111921Z-cefdaloxime-review/review.yaml` | `72d63f189a91283084078fe9c0ec24e6486a73423c6b3912cbf6589cdedbf159` | `72d63f189a91283084078fe9c0ec24e6486a73423c6b3912cbf6589cdedbf159` |
| `reviews/structured/20261021T111935Z-cefdinir-review/review.md` | `792b22ae7ec88af2e68f46883aefba6262b0f023e44737292126b4812f664953` | `792b22ae7ec88af2e68f46883aefba6262b0f023e44737292126b4812f664953` |
| `reviews/structured/20261021T111935Z-cefdinir-review/review.yaml` | `aa55dd15042208d60ce33c6b3677f3adc221fdb4f751565ad9753717156519e6` | `aa55dd15042208d60ce33c6b3677f3adc221fdb4f751565ad9753717156519e6` |
| `reviews/structured/20261021T111944Z-cefditoren-pivoxil-review/review.md` | `f3a0ccbed8f59a4ae27fee86a5fdd856dcb5c6b345c63064a891f8bf888879bf` | `f3a0ccbed8f59a4ae27fee86a5fdd856dcb5c6b345c63064a891f8bf888879bf` |
| `reviews/structured/20261021T111944Z-cefditoren-pivoxil-review/review.yaml` | `6121f7748cdcd78624bc519436e66f0bc40c44ae5fee9be45c412302f3da615b` | `6121f7748cdcd78624bc519436e66f0bc40c44ae5fee9be45c412302f3da615b` |
| `reviews/structured/20261021T111958Z-cefditoren-review/review.md` | `902f2566a74308ec75ed5c5a48ccb6285fc7bfbf934ab78d244a1210bc04d114` | `902f2566a74308ec75ed5c5a48ccb6285fc7bfbf934ab78d244a1210bc04d114` |
| `reviews/structured/20261021T111958Z-cefditoren-review/review.yaml` | `5d3e4f16a3edf82f0efc892cd0f138c58277fcbb4cbc97df57f998c412bf081b` | `5d3e4f16a3edf82f0efc892cd0f138c58277fcbb4cbc97df57f998c412bf081b` |

### PR #1192

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T122229Z-ceftizoxime/review.md` | `b0d43a6152823d2f57d64c0b81b730a828a77484d1e975c6d083083e9269688f` | `b0d43a6152823d2f57d64c0b81b730a828a77484d1e975c6d083083e9269688f` |
| `reviews/structured/20261021T122229Z-ceftizoxime/review.yaml` | `56b44888869b3d4b5b2eb2de84dee14699fab83cd36187fa345ceb4b4f3bdffa` | `56b44888869b3d4b5b2eb2de84dee14699fab83cd36187fa345ceb4b4f3bdffa` |
| `reviews/structured/20261021T122234Z-ceftobiprole/review.md` | `e130eddc34245cb4e95adc7d39bb934cfe92e32f8b1b817befaaf0621107412c` | `e130eddc34245cb4e95adc7d39bb934cfe92e32f8b1b817befaaf0621107412c` |
| `reviews/structured/20261021T122234Z-ceftobiprole/review.yaml` | `8269b7238e43f2674bebd02e5ad0d83fe234e54f2cb24bb24617291d5b55036b` | `8269b7238e43f2674bebd02e5ad0d83fe234e54f2cb24bb24617291d5b55036b` |
| `reviews/structured/20261021T122244Z-ceftolozane-review/review.md` | `a34ce70d1c3d50e56f5217e32092ae6c2603b329bde45176e71ab2d78b1d4d00` | `673aeab8ce2df0ce26163b938386107c0a6698299c141dca63e6e973800525d1` |
| `reviews/structured/20261021T122244Z-ceftolozane-review/review.yaml` | `0b10ed89d308a04ee83504241decb09006c5e7ffd81e444e382fcaeff102566f` | `cf26203aba68a4ba35be8f7f95262ef51bdac08c28f5af2999811006f7502d88` |
| `reviews/structured/20261021T122743Z-ceftriaxone-review/review.md` | `7e21283552dcf749ec45c94b377c016541816797e9b468c4cf7cdd190248ce68` | `42b80624027663cbf9c7dab850de14a62c891557105066b273c38dd4916e8578` |
| `reviews/structured/20261021T122743Z-ceftriaxone-review/review.yaml` | `be6c86645aab4d26598489dd64032f27780242577ffc57c7a52a6e2414976cc7` | `0e0b25f69a8349eebcb1ad798e38ded4b6d47e29a7a40263d524d91ca1b9a09e` |
| `reviews/structured/20261021T122749Z-cefuroxime/review.md` | `8e8f52515a46b2e08bee96c2ee5678400a0dd3e3269781449d5e86db20b6e031` | `8e8f52515a46b2e08bee96c2ee5678400a0dd3e3269781449d5e86db20b6e031` |
| `reviews/structured/20261021T122749Z-cefuroxime/review.yaml` | `862842b9971637307fdd936ea55d770b112532101ce019eb7c6e60cb7035e285` | `862842b9971637307fdd936ea55d770b112532101ce019eb7c6e60cb7035e285` |
| `reviews/structured/20261021T122757Z-cefuzonam/review.md` | `7fcfd55e45d297ecce003e9c7005e858fd4a21720fcacaa9d3f88f0754171715` | `7fcfd55e45d297ecce003e9c7005e858fd4a21720fcacaa9d3f88f0754171715` |
| `reviews/structured/20261021T122757Z-cefuzonam/review.yaml` | `467f5cdba15a389f462c66e0c6641ef753537c2f7245f1dbc42272a02cfda06c` | `467f5cdba15a389f462c66e0c6641ef753537c2f7245f1dbc42272a02cfda06c` |
| `reviews/structured/20261021T122803Z-celesticetin-review/review.md` | `7eba4f43d1f755adc17fda049917d550d18c94e64d6259b941ce5ff31d9824d2` | `7eba4f43d1f755adc17fda049917d550d18c94e64d6259b941ce5ff31d9824d2` |
| `reviews/structured/20261021T122803Z-celesticetin-review/review.yaml` | `bd3557de51796882f2edce3039e1c18f67986348587e2e8f538fbb06bab470b1` | `bd3557de51796882f2edce3039e1c18f67986348587e2e8f538fbb06bab470b1` |
| `reviews/structured/20261021T122809Z-cellocidin-review/review.md` | `d20a6657c0395dd7f302182b60156be8cb1e7f53ca650ade660f7c2ce184a691` | `d20a6657c0395dd7f302182b60156be8cb1e7f53ca650ade660f7c2ce184a691` |
| `reviews/structured/20261021T122809Z-cellocidin-review/review.yaml` | `bee6568a28eb4906fa9dc5fa42cb72cb74284d2cab59bb7688ab3230f7de5ee0` | `bee6568a28eb4906fa9dc5fa42cb72cb74284d2cab59bb7688ab3230f7de5ee0` |
| `reviews/structured/20261021T122817Z-cephalexin-monohydrate-review/review.md` | `00af75b7ee33dde414893a82f9386eb70c176ca9bfe01e93a4e1d8aa8c464f56` | `00af75b7ee33dde414893a82f9386eb70c176ca9bfe01e93a4e1d8aa8c464f56` |
| `reviews/structured/20261021T122817Z-cephalexin-monohydrate-review/review.yaml` | `c2f31b0233e5a947f831eda82241dc339903892c6d1722a07d2973660a13244a` | `c2f31b0233e5a947f831eda82241dc339903892c6d1722a07d2973660a13244a` |
| `reviews/structured/20261021T122823Z-cephalexin-review/review.md` | `96b3b054422ff743df846ea9742e28395361e591e231b625b5cd53882863fd0b` | `96b3b054422ff743df846ea9742e28395361e591e231b625b5cd53882863fd0b` |
| `reviews/structured/20261021T122823Z-cephalexin-review/review.yaml` | `551893a60484c0e6aa20661a58987e4e59f2ad013e1c669c44c7b6474244a26b` | `551893a60484c0e6aa20661a58987e4e59f2ad013e1c669c44c7b6474244a26b` |

### PR #1201

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T142916Z-delafloxacin-review/review.md` | `dd490235f294fa7536cfe1ef1c4830a95a06e08c9cbf7a3793bcc837e7ab70c2` | `dd490235f294fa7536cfe1ef1c4830a95a06e08c9cbf7a3793bcc837e7ab70c2` |
| `reviews/structured/20261021T142916Z-delafloxacin-review/review.yaml` | `b32630c7efd30ecf867ec8cf31160d01b3d37b89914cc21a28d595ed0abe8dc6` | `b32630c7efd30ecf867ec8cf31160d01b3d37b89914cc21a28d595ed0abe8dc6` |
| `reviews/structured/20261021T142926Z-delamanid-review/review.md` | `65bae16cabdb6d157f164a5002d72f93bfb6b8af81fa907743d159b26f3f8ef3` | `717cbdb12264500db20388513b1d81af9a6e1d69c9704914e6134c30b5306550` |
| `reviews/structured/20261021T142926Z-delamanid-review/review.yaml` | `eb5de3a49e45e688d1ea0d38cf525d7a122b5e3ed24573ca1fee9848cdf4357a` | `d6748373bc94d9065a5d0c103ca98fb0871f16f47ce76c82500a8c7d33a65d96` |
| `reviews/structured/20261021T143141Z-demeclocycline-hydrochloride-review/review.md` | `dfb9a95a6bd4fae11af711cdca160faf16cfbab057873d52c111b53421267e57` | `dfb9a95a6bd4fae11af711cdca160faf16cfbab057873d52c111b53421267e57` |
| `reviews/structured/20261021T143141Z-demeclocycline-hydrochloride-review/review.yaml` | `77594396e284f8a85c7f373c6036ff5629ea94f99edcad8549d67dda03b7d42a` | `77594396e284f8a85c7f373c6036ff5629ea94f99edcad8549d67dda03b7d42a` |
| `reviews/structured/20261021T143156Z-demeclocycline-review/review.md` | `1bd637728cb44145fc5bf8e8143bc58a8e8741c1aafa6b55670257ab9e49291d` | `1bd637728cb44145fc5bf8e8143bc58a8e8741c1aafa6b55670257ab9e49291d` |
| `reviews/structured/20261021T143156Z-demeclocycline-review/review.yaml` | `eecaec96ec2e586b8ba10ee65aa545208f3babc6a972a4a74f64ac23a172e31b` | `eecaec96ec2e586b8ba10ee65aa545208f3babc6a972a4a74f64ac23a172e31b` |
| `reviews/structured/20261021T143246Z-deoxyherqueinone-1-review/review.md` | `5268a5d066d43c7e752e6be0a749b29e806376bda8da9e3726bc2ae95aaae545` | `5268a5d066d43c7e752e6be0a749b29e806376bda8da9e3726bc2ae95aaae545` |
| `reviews/structured/20261021T143246Z-deoxyherqueinone-1-review/review.yaml` | `f0f94c0e10b472f09477a48606dc41503de2bd6678cb573614e446e5263c2e1e` | `f0f94c0e10b472f09477a48606dc41503de2bd6678cb573614e446e5263c2e1e` |
| `reviews/structured/20261021T143255Z-deoxyherqueinone-review/review.md` | `d8560ce0733ab04285c40608186b232068c52ae52e9216a64df8dd7944be1f88` | `d8560ce0733ab04285c40608186b232068c52ae52e9216a64df8dd7944be1f88` |
| `reviews/structured/20261021T143255Z-deoxyherqueinone-review/review.yaml` | `77d47e0ef77772c1cd8b0b2c865ea64ac1149472f1e617de85a065bb96ddc84a` | `77d47e0ef77772c1cd8b0b2c865ea64ac1149472f1e617de85a065bb96ddc84a` |
| `reviews/structured/20261021T143305Z-deoxyviolacein-review/review.md` | `b3330cddeefbc55473d49eb18f677d73608925665d487c99e718e07c6f3dd452` | `b3330cddeefbc55473d49eb18f677d73608925665d487c99e718e07c6f3dd452` |
| `reviews/structured/20261021T143305Z-deoxyviolacein-review/review.yaml` | `94b8f8f3b8aa903702c8436b76ce52935681a87f4469f245d129950e138b98d9` | `94b8f8f3b8aa903702c8436b76ce52935681a87f4469f245d129950e138b98d9` |
| `reviews/structured/20261021T143320Z-dextrofloxacin-review/review.md` | `722045fe24806cb721608c8ec9a41b2eea7b24c0ef198cd3de53d8afc245ae15` | `722045fe24806cb721608c8ec9a41b2eea7b24c0ef198cd3de53d8afc245ae15` |
| `reviews/structured/20261021T143320Z-dextrofloxacin-review/review.yaml` | `029fd99e91178fa51ff93ce17fa0a71b3a7565113f6abc81659e4bd01bd0d88a` | `029fd99e91178fa51ff93ce17fa0a71b3a7565113f6abc81659e4bd01bd0d88a` |
| `reviews/structured/20261021T143640Z-dibekacin-review/review.md` | `370884e6c0a13a18210de70e1e40eb89d36874ef3ae1f8e08e09cf80262646d9` | `370884e6c0a13a18210de70e1e40eb89d36874ef3ae1f8e08e09cf80262646d9` |
| `reviews/structured/20261021T143640Z-dibekacin-review/review.yaml` | `a8159eafb759fb68e8883bb85538072769b8b73a1163ad59ed920357e9002750` | `a8159eafb759fb68e8883bb85538072769b8b73a1163ad59ed920357e9002750` |
| `reviews/structured/20261021T143959Z-dichlorvos-review/review.md` | `5d6af692a2411118d60091338e6c343545095ae5a30a5c5ca4cd773c9a21f10d` | `5d6af692a2411118d60091338e6c343545095ae5a30a5c5ca4cd773c9a21f10d` |
| `reviews/structured/20261021T143959Z-dichlorvos-review/review.yaml` | `b5e77c8f8d11696bda1f6ad700693e48a76bd81bbed1d464a53e9b6f1d74cc35` | `b5e77c8f8d11696bda1f6ad700693e48a76bd81bbed1d464a53e9b6f1d74cc35` |

### PR #1206

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T153655Z-entrectinib-review/review.md` | `2e762c0ec1facc83451d6122489feb68757c0cf14d5dab9114ffabf202c90e86` | `597264624ca3dd4db1c6d8f95e0a3a16ebbaf6c211a66fb3ba68eaaf486fd05e` |
| `reviews/structured/20261021T153655Z-entrectinib-review/review.yaml` | `28af3fdf8571beb9ace081babff9cd01fb2fb517bdd50a93ed062f49f82e0874` | `7a7d80d7e7a564df6b25bcd35ced6f97ed10807deff6001f7150848ccd2f2f49` |
| `reviews/structured/20261021T153701Z-epicillin-review/review.md` | `33fda60a763a00fe0ec767f712eefdbbf68562d1601257a81c0afd8b7da7cb31` | `33fda60a763a00fe0ec767f712eefdbbf68562d1601257a81c0afd8b7da7cb31` |
| `reviews/structured/20261021T153701Z-epicillin-review/review.yaml` | `4b2356724cd805654734a5ca6039ef5d4e8ad43e4df498e63627d66ce4b4f55b` | `4b2356724cd805654734a5ca6039ef5d4e8ad43e4df498e63627d66ce4b4f55b` |
| `reviews/structured/20261021T153707Z-epidermin-review/review.md` | `0fbc7897e04f4fdda2b0f0e7309aa3ac5225326e97ad76dcee1f8745a1f8f403` | `0fbc7897e04f4fdda2b0f0e7309aa3ac5225326e97ad76dcee1f8745a1f8f403` |
| `reviews/structured/20261021T153707Z-epidermin-review/review.yaml` | `c8fbeb9aba532eb0f02e2f1e4d7df7c846ca8b69de2896b88a792a49b99017d0` | `c8fbeb9aba532eb0f02e2f1e4d7df7c846ca8b69de2896b88a792a49b99017d0` |
| `reviews/structured/20261021T153922Z-epinecidin-1-review/review.md` | `dafede1ef776e61f113358d99bf20edb31b2876af4b7616a5dbcdf74ac8c4c64` | `dafede1ef776e61f113358d99bf20edb31b2876af4b7616a5dbcdf74ac8c4c64` |
| `reviews/structured/20261021T153922Z-epinecidin-1-review/review.yaml` | `3c5ea8457c12c244d9ff3e8892336210fe8706eee16d02c5dbef45121b0ff110` | `3c5ea8457c12c244d9ff3e8892336210fe8706eee16d02c5dbef45121b0ff110` |
| `reviews/structured/20261021T153932Z-epithienamycin-e-review/review.md` | `5c7b1308b84934245e4a69e497e8139fbbd4a8382a7234799281f919c4025083` | `5c7b1308b84934245e4a69e497e8139fbbd4a8382a7234799281f919c4025083` |
| `reviews/structured/20261021T153932Z-epithienamycin-e-review/review.yaml` | `24abb826d37b6271b25989cc51830abf284f7acdfd6fc23a0862a9862f6e6c02` | `24abb826d37b6271b25989cc51830abf284f7acdfd6fc23a0862a9862f6e6c02` |
| `reviews/structured/20261021T154000Z-equisetin-review/review.md` | `ad5bce84a6d64a65bc3e834db2069be66dcf013ddf16edd3e834ba2ea25fb4fa` | `ad5bce84a6d64a65bc3e834db2069be66dcf013ddf16edd3e834ba2ea25fb4fa` |
| `reviews/structured/20261021T154000Z-equisetin-review/review.yaml` | `010e4445748cfe03593f2100820508ec980981354d18f899b8bf08d5c0391a29` | `010e4445748cfe03593f2100820508ec980981354d18f899b8bf08d5c0391a29` |
| `reviews/structured/20261021T154007Z-eravacycline-review/review.md` | `e61525ded1d37aad56319d248dacae9bf238e9ffeea9d3a7557223da56649b51` | `63b39279baad6fe5c8caf430e27aff304f42b058221cf57f1000572992c4fc2e` |
| `reviews/structured/20261021T154007Z-eravacycline-review/review.yaml` | `9e7cfa0e23701cd87ad334f3a878720919308d863cbb27048f5bf2ce008a891a` | `fc18c30b6fd533f2b4748bc8b617c359c256eeda9b17864e4362d5f675c473aa` |
| `reviews/structured/20261021T154231Z-erdasporine-a-review/review.md` | `7ca9335440f20f1f668ff89d3e8b068020aa8d60b2ecb7d74d045ce14d3cca5f` | `145e62d9561632cba73c0c168fb06cd3b8c3b7316a071573851e541797360883` |
| `reviews/structured/20261021T154231Z-erdasporine-a-review/review.yaml` | `028a0af9cd88bc668ac3c4fe10ad0a7ef2528386d56134e325f37263492f259c` | `dfcd10196bcd0aef7576b028cec6de1bbadb71f9dd29797e547fa2eac4a84240` |
| `reviews/structured/20261021T154240Z-erdasporine-b-review/review.md` | `2bfe8cf276cfd085c4b8d6a73309a7d068f24429d25eff911fe56e4959fe41bf` | `c2a70651ec964c9a503e34161f7123f0161733272e0e2bfd97a072d5ae8e6056` |
| `reviews/structured/20261021T154240Z-erdasporine-b-review/review.yaml` | `732955b06d3c08dd96917d880278c20a23d3b9e4deeaddf700b05bf6aeb31762` | `7781af9f4b30a5976c2fff51a5ec831cf493901cd4ff2fbc2be32954d4c4379c` |
| `reviews/structured/20261021T154253Z-erdasporine-c-review/review.md` | `693703e2c4c4bf6a40ea61be31a8a0fc9d8be92bcd709efe615534857b948094` | `a4bd59a9283c0dbda9284bb513dae7582170901d4180e3d454893374d60939e4` |
| `reviews/structured/20261021T154253Z-erdasporine-c-review/review.yaml` | `a777dbd9483c7712e2bd43de683152ab80fb6f27a9c87b79b2b917ae51cefe90` | `c0d8582f7005a610474338ebcf4363172543357efa90daffcc4a6e460da7867b` |

### PR #1208

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T160145Z-etrasimod-review/review.md` | `f017b96a786afa270120ecba0e5976f72d4f4636d7469912042832c3191688d1` | `f017b96a786afa270120ecba0e5976f72d4f4636d7469912042832c3191688d1` |
| `reviews/structured/20261021T160145Z-etrasimod-review/review.yaml` | `580d2324ddcde40676ee8c87bb8c00753493388166501b71697dc5569704ff86` | `580d2324ddcde40676ee8c87bb8c00753493388166501b71697dc5569704ff86` |
| `reviews/structured/20261021T160153Z-eugenol-review/review.md` | `7d3128e0a089d1988666dff61605898a5f1731604e83f60c1a49e5b224924e4e` | `7d3128e0a089d1988666dff61605898a5f1731604e83f60c1a49e5b224924e4e` |
| `reviews/structured/20261021T160153Z-eugenol-review/review.yaml` | `2e8b89d7c2eb6449931a16f1e938fd976b265e59db9c10ccd648e6303bc652ab` | `2e8b89d7c2eb6449931a16f1e938fd976b265e59db9c10ccd648e6303bc652ab` |
| `reviews/structured/20261021T160624Z-evernimicin-review/review.md` | `e479f8265eba92b263fa9e17465597e72a8edd3df7da60f68860c4311eee351c` | `25295a0056aef11e4162abe90afbb9aea15c07cb8fcf39adb9fb80bc5654fbae` |
| `reviews/structured/20261021T160624Z-evernimicin-review/review.yaml` | `75ec46580aa5bdcd039ce554b6a97b2aac7f1a370fba89e2fc464e475789bdac` | `77f6925ef8c433fb3c8f2d790d62fff4306aa7e672d5e9d14f5ed6b7e0c83bee` |
| `reviews/structured/20261021T160635Z-factumycin-review/review.md` | `d9abc6d2da2e766e2d1877e08efe50509dc3461e8b2f4ac4f8b7f59a6709fd1e` | `d9abc6d2da2e766e2d1877e08efe50509dc3461e8b2f4ac4f8b7f59a6709fd1e` |
| `reviews/structured/20261021T160635Z-factumycin-review/review.yaml` | `0b7d432e388c62944d592734b62093b891bdcc376571d416d3acc0ab33abf896` | `0b7d432e388c62944d592734b62093b891bdcc376571d416d3acc0ab33abf896` |
| `reviews/structured/20261021T160803Z-faropenem-review/review.md` | `afabb69e2e9a9259092c12024dd1524700bf8cec504be0aa11772c6db69a0b30` | `4ccbf1728ee2192784b1997e92b02b5e8082f466c9f7000d6daf1fcbbeaf5795` |
| `reviews/structured/20261021T160803Z-faropenem-review/review.yaml` | `f9f484b3b53eb1e2b672fda7a35fdfdf6ba6c24b8886229d66da224211751418` | `0a046a6349c930c57fae53aff000981d13f39576171cb10ab85e7c656c9f092b` |
| `reviews/structured/20261021T160810Z-fasamycin-a-review/review.md` | `fe3ac4907332c539655fccd48c9eeeafb334a8dd7a53117bcc8d0b51a9a0e019` | `fe3ac4907332c539655fccd48c9eeeafb334a8dd7a53117bcc8d0b51a9a0e019` |
| `reviews/structured/20261021T160810Z-fasamycin-a-review/review.yaml` | `02a301e8987d0ad478b665f81e925ff6d088369f3360a5ace6794bd630b9763f` | `02a301e8987d0ad478b665f81e925ff6d088369f3360a5ace6794bd630b9763f` |
| `reviews/structured/20261021T160817Z-fasamycin-b-review/review.md` | `8ff651beddaa87aaa454511c713f5392c972dbfb51dc48e21dbda2542bbc2b8d` | `8ff651beddaa87aaa454511c713f5392c972dbfb51dc48e21dbda2542bbc2b8d` |
| `reviews/structured/20261021T160817Z-fasamycin-b-review/review.yaml` | `d16fa7bc749f01985a1f7aa62c83ae23d3511aed6c0c391cf51587c2cf77b87f` | `d16fa7bc749f01985a1f7aa62c83ae23d3511aed6c0c391cf51587c2cf77b87f` |
| `reviews/structured/20261021T160824Z-fasamycin-g-review/review.md` | `96f0ba1d1d8e3879474d968d5b141414864813a65fe9a358ac17374116c719d1` | `462065252fadf5a078a7d5b2072b438f40bca290436cfe58b3015eb23dd1dd8f` |
| `reviews/structured/20261021T160824Z-fasamycin-g-review/review.yaml` | `d2ee73bba854665c359e576d5f4e2646e3403343cc627f044f8ff00b07787c31` | `259247da836c4a4f7fe6b101bf40e8b6dadfcbbb2be8734086a065bee81d7888` |
| `reviews/structured/20261021T160830Z-fasamycin-h-review/review.md` | `fdd59e9061c6d9853ab41538c8a249ca741a614947359c7cf940f78a4c6672af` | `9191456f566d62bd632b77a80a5816e97a50a1b820f6b9b73fa81ab8d3eda45f` |
| `reviews/structured/20261021T160830Z-fasamycin-h-review/review.yaml` | `6e6554c6ec08e016223b98546c2d5ae9e8001cb1d40dbc1ba97530a5ef738a72` | `b4452c0ab1c838b51d334a065435a41418032b492b19fa3719f22776defb1ca6` |
| `reviews/structured/20261021T160837Z-fasamycin-i-review/review.md` | `2db4331d3bf73443af9a26009673c12e902f390219653e7b7edd29a6ca961dd5` | `fbd5ea8541c3a50e7a59336477a7ed3897353219aa0189ab48f3ac961f19fa7e` |
| `reviews/structured/20261021T160837Z-fasamycin-i-review/review.yaml` | `c1eecfb071cad7571c3bd692d2281be8eab07ec2fe82f0d9e0876665761e26b6` | `bf871b0dd93b13df6b9367854a5b3c672815bf2191fbc419981b4e325a8cc6dd` |

### PR #1209

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `reviews/structured/20261021T161208Z-fasamycin-j-review/review.md` | `a0a57dd179637338d888094c3fe1eb2fb380633edf68a49c4b41b725191edcce` | `71dfa78cb5387d4009e461e3ee86241ba7c679a55f1478c15e3054fd46f2b226` |
| `reviews/structured/20261021T161208Z-fasamycin-j-review/review.yaml` | `c2da34bd7d68931d9d369f4c8dc04b3dabe1f2b309b79608dd7cfcd002be072a` | `8df0e72e7e1ebfdb72e64faa1d8fea3d209a52668ff729de84fd4a16c5f23a13` |
| `reviews/structured/20261021T161215Z-fasamycin-k-review/review.md` | `cb5206839ee1c8a76396acfd6aa3aa22f25e4f3fd69a2fd9175927f13023417e` | `c7c6b052ac4e6941d617c4fa4416997fded0abd1bca1b78f35f3f80ca2e0c405` |
| `reviews/structured/20261021T161215Z-fasamycin-k-review/review.yaml` | `7a54ec493e94aef08677fa481370e1c5774ad0e33f44ad746cf62f363da86184` | `62743b4cfe24259b34aa9a76b94d67c19036713493bffc993dfed1e8f782bf82` |
| `reviews/structured/20261021T161218Z-fatsicarpain-a-review/review.md` | `078485f735306072ee12bf1a04448a5928873306795a6722c6a099d5d62de269` | `078485f735306072ee12bf1a04448a5928873306795a6722c6a099d5d62de269` |
| `reviews/structured/20261021T161218Z-fatsicarpain-a-review/review.yaml` | `65977fed1d754950abeb521e4bf23eda2a201ff113378c884cd3bc63db3eb653` | `65977fed1d754950abeb521e4bf23eda2a201ff113378c884cd3bc63db3eb653` |
| `reviews/structured/20261021T161223Z-fatsicarpain-c-review/review.md` | `2345979557953b68dd1f8e5e7ada7a97eff717ff391aebbefdc64ff1b8783fa0` | `2345979557953b68dd1f8e5e7ada7a97eff717ff391aebbefdc64ff1b8783fa0` |
| `reviews/structured/20261021T161223Z-fatsicarpain-c-review/review.yaml` | `bc8d4d6ba9ca16638c654d9865f1eb2e8d0075219764b7a80d67a3f067db2d1d` | `bc8d4d6ba9ca16638c654d9865f1eb2e8d0075219764b7a80d67a3f067db2d1d` |
| `reviews/structured/20261021T161236Z-fatsicarpain-f-review/review.md` | `a65e88ea98ebfebd2c1f0f7db4d77fba16d4be88ebac8e8d68a6f5635ffcf358` | `a65e88ea98ebfebd2c1f0f7db4d77fba16d4be88ebac8e8d68a6f5635ffcf358` |
| `reviews/structured/20261021T161236Z-fatsicarpain-f-review/review.yaml` | `b83cbe00873a1ab5e8f7c77897e3108657be41bba884f3b9ffcd3a6c021055d2` | `b83cbe00873a1ab5e8f7c77897e3108657be41bba884f3b9ffcd3a6c021055d2` |
| `reviews/structured/20261021T161709Z-fellutanine-review/review.md` | `cb302f3392490578128adad63551b4fad91bb7868446880454c963ae056d6600` | `cb302f3392490578128adad63551b4fad91bb7868446880454c963ae056d6600` |
| `reviews/structured/20261021T161709Z-fellutanine-review/review.yaml` | `043821c3b2bfdfb99e515d4a09638855cb534cf765e92fc28e5d1c3c320b87d7` | `043821c3b2bfdfb99e515d4a09638855cb534cf765e92fc28e5d1c3c320b87d7` |
| `reviews/structured/20261021T161717Z-fenticonazole-nitrate-review/review.md` | `6d7619b62d9d168377558dde888162f6b29693b853a096033079d17e135c426a` | `6d7619b62d9d168377558dde888162f6b29693b853a096033079d17e135c426a` |
| `reviews/structured/20261021T161717Z-fenticonazole-nitrate-review/review.yaml` | `1593f67221e31584314b73d2bb94a37bc847f687d05bdf3d6d3c019779375158` | `1593f67221e31584314b73d2bb94a37bc847f687d05bdf3d6d3c019779375158` |
| `reviews/structured/20261021T161725Z-ferruginol-review/review.md` | `f1f234a5a8096de613512f0bc5bc5c333ad78369abe06fa6880ffc4dd9c5229b` | `f1f234a5a8096de613512f0bc5bc5c333ad78369abe06fa6880ffc4dd9c5229b` |
| `reviews/structured/20261021T161725Z-ferruginol-review/review.yaml` | `ccb03cc2ba00144b1a702185225a98041c01aa05bc449934cbdb6d2c87195474` | `ccb03cc2ba00144b1a702185225a98041c01aa05bc449934cbdb6d2c87195474` |
| `reviews/structured/20261021T161914Z-fidaxomicin-review/review.md` | `6a2cd43f988c1b171724fc822b13fd1197cfce122054fa1808241d3852d0d21f` | `6a2cd43f988c1b171724fc822b13fd1197cfce122054fa1808241d3852d0d21f` |
| `reviews/structured/20261021T161914Z-fidaxomicin-review/review.yaml` | `6916d2e89e1b3a96684344ba60c51f0b084d14f7324c2b56f21810b179c85481` | `6916d2e89e1b3a96684344ba60c51f0b084d14f7324c2b56f21810b179c85481` |
| `reviews/structured/20261021T162053Z-finafloxacin-review/review.md` | `250a32d7b8e2c1877eb05fbbf6669757098cb8f5d74b133fabcbbe6bab62ab14` | `250a32d7b8e2c1877eb05fbbf6669757098cb8f5d74b133fabcbbe6bab62ab14` |
| `reviews/structured/20261021T162053Z-finafloxacin-review/review.yaml` | `1cffa3b038ad5d0673324fdf0d962141a6d6af7f0a90f637c9aa008eeae2b1ac` | `1cffa3b038ad5d0673324fdf0d962141a6d6af7f0a90f637c9aa008eeae2b1ac` |
