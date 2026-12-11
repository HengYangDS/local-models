# 模型权重的校验记录

本仓库自己下载的权重，逐文件记下大小和 sha256。Ollama 存储和 Hugging Face 缓存里的模型记在
`~/projects/agentic-workstation-notes/models.md`；两份记录覆盖的目录不重叠，各自是各自那部分的唯一记录。

记录的是身份，不是文件本身：权重在 `build/` 下，被 `.gitignore` 排除，仓库里只有这份清单和评测代码。

## 六个包

| 包                    | 上游仓库                                  | revision                                   | 文件 | 字节           | 与上游清单的比对                                                            |
| --------------------- | ----------------------------------------- | ------------------------------------------ | ---- | -------------- | --------------------------------------------------------------------------- |
| `ltx-2.3-mlx-q8`      | `dgrauet/ltx-2.3-mlx-q8`                  | `69f8f11996b7b2ee54e82d0db7a5acad14b8685d` | 14   | 29,754,520,490 | 清单里 7 个 LFS 文件与 sha256 一致；其余 7 个小文件清单未记 oid，只记本地值 |
| `gemma-3-12b-it-4bit` | `mlx-community/gemma-3-12b-it-4bit`       | `86cc6a8dedbc456dd0e4af01a9d09f396f77e558` | 14   | 8,068,019,732  | 4 个 LFS 文件一致；10 个小文件只记本地值。LTX-2.3 的文本塔                  |
| `ltx-2.5-mlx-q8`      | `dgrauet/ltx-2.5-mlx-q8`                  | `746ca9aacb697d2c739f544d68b584214dedcc75` | 27   | 74,718,757,219 | 15 个 LFS 文件一致；12 个小文件只记本地值；两次下载各有校验回执             |
| `acestep-1.5`         | `ACE-Music/Ace-Step1.5`                   | `19671f406d603126926c1b7e2adc169acbcade22` | 26   | 10,092,095,115 | 26 个文件里 24 个一致；2 个 `.py` 由 ACE-Step 包写入，见下                  |
| `flux2-klein-4b-q4`   | `mflux-community/flux2-klein-4b-mflux-q4` | `794cd159538149ad9830848508c31f0ea7088e58` | 13   | 4,619,704,206  | 13 个文件与下载时 etag 逐一一致                                             |
| `z-image-turbo-q4`    | `mflux-community/z-image-turbo-mflux-q4`  | `f427e257d8e6ffa03edd4d9ac554a05809da456c` | 13   | 5,902,988,435  | 13 个文件与下载时 etag 逐一一致                                             |

2026-12-12 用下面的命令全量复算过一遍：六个包的文件大小与 sha256 与本记录一致。LTX-2.5 还留着两次下载后的回执，`build/evidence/video/weights/ltx25-fetch-done.json` 记 25 个文件 `ok`、`bad` 与 `missing` 皆空，`ltx25-dev-done.json` 记 dev 权重与蒸馏 LoRA 各 `ok`。

## ACE-Step 这一包的两点特殊

- `.gitattributes`（1,740 字节）与 `README.md`（5,496 字节）在上游清单里，但下载清单 `files.txt` 只选了 26 个文件，这两个没有下。不影响运行，所以本记录只记本地实有的 26 个文件。
- `acestep-v15-turbo/configuration_acestep_v15.py`（本地 212 字节）与 `modeling_acestep_v15_turbo.py`（本地 108,712 字节）不是下载来的：第一个只有三行，是从 `acestep.models.common` 转发配置的壳；两个都与上游 revision 的版本（13,130 与 96,036 字节）不同，是安装的 ACE-Step 包写进去的。本记录记的是本地实际运行的这一份，所以重新下载这包会让这两行报出变化。

## 逐文件记录

每行三栏，制表符分隔：相对 `build/` 的路径、字节数、sha256。

```text rec-ltx-2.3-mlx-q8
evidence/video/weights/ltx-2.3-mlx-q8/LICENSE	19197	c325da090976a313b214bf0d6a1738003b96505c01c46043e80edc200a72c147
evidence/video/weights/ltx-2.3-mlx-q8/README.md	2969	b8d2d43211216ce2668dc5f2c65460da59d63db3f3900dbbfbc5c57ee96aded1
evidence/video/weights/ltx-2.3-mlx-q8/audio_vae.safetensors	106509048	442119db8eaf976f83a105cc8c5f2c930e0f625062f9776b10adcdb7bc96c416
evidence/video/weights/ltx-2.3-mlx-q8/config.json	951	2dd64d4f8b7a385b0471a23a6e2069e4bc0f9d9903fc289347b2e4cac3c776ec
evidence/video/weights/ltx-2.3-mlx-q8/connector.safetensors	6344495512	5885c2bd7af4e761b3257cf5b17bc1fdb2d187cea3ca520ea723b6a129b7029f
evidence/video/weights/ltx-2.3-mlx-q8/embedded_config.json	7234	c09755357e21d2b2eb15ea2b5c3c11f1e6b44c514ebb6d8babeee30e86f7bd14
evidence/video/weights/ltx-2.3-mlx-q8/quantize_config.json	100	aebe5755de31b1619d5d50b5f6fdc1e53123097505c328cfddb45b4ebc4e447b
evidence/video/weights/ltx-2.3-mlx-q8/spatial_upscaler_x2_v1_1.safetensors	995745061	755f69dcb8a3f9589045925eb4a2237e9969f9c026a016393bc395e65ebd5788
evidence/video/weights/ltx-2.3-mlx-q8/spatial_upscaler_x2_v1_1_config.json	275	c0646d97bf1bc3fa6e66ec7d17f16ef31b717e64bf86474b7dc3993b6c42346a
evidence/video/weights/ltx-2.3-mlx-q8/split_model.json	1893	9a859b69891a562c4600bc89341e66361689eda0022fa27ebfcb97aa3eddfff6
evidence/video/weights/ltx-2.3-mlx-q8/transformer-distilled-1.1.safetensors	20597189549	3f5c0254c9d94abe9c913944f22bc821139010b9f1b72e65e252a50efcc74d4d
evidence/video/weights/ltx-2.3-mlx-q8/vae_decoder.safetensors	814349531	f404026fe0b59418eaec4a3fcdc474125c798f0b787dc390f6eb4e79934d4160
evidence/video/weights/ltx-2.3-mlx-q8/vae_encoder.safetensors	637885319	1512f5ef8387901db0baecb328690676e2667ddf2b63e28f8e6645188c1a8c06
evidence/video/weights/ltx-2.3-mlx-q8/vocoder.safetensors	258313851	410cee86c14f76956bf487d153211ef15050fe8bf51f86d47a1d27ca6e3ba287
```

```text rec-gemma-3-12b-it-4bit
evidence/video/weights/gemma-3-12b-it-4bit/README.md	945	e6cbf9a42bcd91e2ca8299ba0c509b3b4df5d565b59866ccca79c2f3cbe6a6a0
evidence/video/weights/gemma-3-12b-it-4bit/added_tokens.json	35	50b2f405ba56a26d4913fd772089992252d7f942123cc0a034d96424221ba946
evidence/video/weights/gemma-3-12b-it-4bit/chat_template.json	1615	fe16baf728db49457cde32802cd7efc0ac8a7a9877dbe22fe3322b2d9dc6ccd9
evidence/video/weights/gemma-3-12b-it-4bit/config.json	1141	73ed96a3f1d596fcf3c07f17ed7e4358fd99be688c97da45f2464fd48dd069ed
evidence/video/weights/gemma-3-12b-it-4bit/generation_config.json	192	e04ecb65db447404710114fb282baaac482d22a95e2244ecaab428b81672ba78
evidence/video/weights/gemma-3-12b-it-4bit/model-00001-of-00002.safetensors	5367455313	995cbd05b7bfd8f5ab5307b476eb5496b5ec3f5256a9dd26366236ce8816c93f
evidence/video/weights/gemma-3-12b-it-4bit/model-00002-of-00002.safetensors	2661219935	8b7af7eb5ff32109fc65cbcd0af5b8016ac0de46df17f40705f043f899495333
evidence/video/weights/gemma-3-12b-it-4bit/model.safetensors.index.json	108605	788cc42a1a92835df62d9a3791f47105f63504c7c404637a73288e9b11bc7b82
evidence/video/weights/gemma-3-12b-it-4bit/preprocessor_config.json	570	f688d6bb20c5017601c4011de7ca656da8485b540b05013efdaf986c0fcc918d
evidence/video/weights/gemma-3-12b-it-4bit/processor_config.json	70	3ffd5f11778dc73e2b69b3c00535e4121e1badf7018136263cd17b5b34fbaa53
evidence/video/weights/gemma-3-12b-it-4bit/special_tokens_map.json	662	2f7b0adf4fb469770bb1490e3e35df87b1dc578246c5e7e6fc76ecf33213a397
evidence/video/weights/gemma-3-12b-it-4bit/tokenizer.json	33384568	4667f2089529e8e7657cfb6d1c19910ae71ff5f28aa7ab2ff2763330affad795
evidence/video/weights/gemma-3-12b-it-4bit/tokenizer.model	4689074	1299c11d7cf632ef3b4e11937501358ada021bbdf7c47638d13c0ee982f2e79c
evidence/video/weights/gemma-3-12b-it-4bit/tokenizer_config.json	1157007	0d95398b39395e5cfb290683a78f3fb0551223c672d8b033333c1a5307473760
```

```text rec-ltx-2.5-mlx-q8
evidence/video/weights/ltx-2.5-mlx-q8/LICENSE	34441	f73a218c7d5acb02e607d6ac3b1ae11f26b346f08674e0cbad3f0f0e600244e1
evidence/video/weights/ltx-2.5-mlx-q8/README.md	2410	4ae56d7c5b7467aca173437dd39a5518829b57998e249cdc60b54a930dcdb9b3
evidence/video/weights/ltx-2.5-mlx-q8/audio_vae.safetensors	106510732	847a62b7b20691a55fe9c097f5d745eb4bbcc1f68bdeeb570140dfeec5175624
evidence/video/weights/ltx-2.5-mlx-q8/chat_template.jinja	17466	36e3a42e5cf14cd0020e72d92e1fdd9970f59b82170e421f0cbe1bb42bead3f0
evidence/video/weights/ltx-2.5-mlx-q8/connector.safetensors	4032375032	dd1273769b8b7ada9edd3887999c8384d2357f91cce21ad4ac09f5816b2d70d5
evidence/video/weights/ltx-2.5-mlx-q8/duration_head.safetensors	3808466	9b2d78ade8aced87586523c795b8b76c6241516b8ea7bf969b6fa5818f0e1604
evidence/video/weights/ltx-2.5-mlx-q8/embedded_config.json	2557	880a7c558adab874ea6b2e4f7f463e9343bc241caa05dddc3c0ce12d1af87cd1
evidence/video/weights/ltx-2.5-mlx-q8/generation_config.json	255	c70f87dc2995fc43406c0bcfb41b69c6d31c2d0c033fa09e536ffabc091ae24c
evidence/video/weights/ltx-2.5-mlx-q8/ltx-2.5-22b-distilled-lora-450-bf16.safetensors	8899889568	86370bbf79a9eb4edaa158907e2b48a5188fe4c5dc8ce30c7eb8f2f131a9bbf5
evidence/video/weights/ltx-2.5-mlx-q8/processor_config.json	1382	6b938e76555b3e9946890770e1abcd442a4718f34041a58e8139dc8ad34545c9
evidence/video/weights/ltx-2.5-mlx-q8/quantize_config.json	213	d9ae9dd7531ba373b9bb91c93782e425b2223b9b68ea6e83a765c566de533b20
evidence/video/weights/ltx-2.5-mlx-q8/spatial_upscaler_x2_v1_0.safetensors	995745336	a6306165ccd89cc55833d88cf0b8713b1a80e968bbe87fa28ac5d458403dc240
evidence/video/weights/ltx-2.5-mlx-q8/spatial_upscaler_x2_v1_0_config.json	275	c0646d97bf1bc3fa6e66ec7d17f16ef31b717e64bf86474b7dc3993b6c42346a
evidence/video/weights/ltx-2.5-mlx-q8/split_model.json	1028	c14f2ec20fe61ec610aa349be049adbf84225d51146e089b7600b489d1814d6b
evidence/video/weights/ltx-2.5-mlx-q8/temporal_upscaler_x2_v1_0.safetensors	261945832	4ec58030a2430566ee5fb4ed8b3f24500b098758f967f7c68569b7cb42aed1ea
evidence/video/weights/ltx-2.5-mlx-q8/temporal_upscaler_x2_v1_0_config.json	273	f890af9e95cde921d6e2eb6c334742a81c53c25c3fdc817b4b363622e2c08f3f
evidence/video/weights/ltx-2.5-mlx-q8/text_encoder.safetensors	16013053557	1becd18288424a5aa9d66c5e182092dde40277bcf2db38a1c64b150b85d76016
evidence/video/weights/ltx-2.5-mlx-q8/text_encoder_config.json	4377	93adb89db8aebd1f9b1a0e897d5ffff1014ac30a1e9f9c2756134c628ac86a63
evidence/video/weights/ltx-2.5-mlx-q8/tokenizer.json	32169626	cc8d3a0ce36466ccc1278bf987df5f71db1719b9ca6b4118264f45cb627bfe0f
evidence/video/weights/ltx-2.5-mlx-q8/tokenizer_config.json	2749	2440d3d0e82adc20d849630ff13c008d852b2e41545a785bb1deb449c9cbac68
evidence/video/weights/ltx-2.5-mlx-q8/transformer-dev.safetensors	20595222296	6a19e79cdee8f77458b9744a92ff89b9b8085ded992bae935dfe839cab8c642d
evidence/video/weights/ltx-2.5-mlx-q8/transformer-distilled.safetensors	20595222296	451105f92aab7f6809a02e8cfc4959279e2ecbf64c8162c68f23012bd33add2c
evidence/video/weights/ltx-2.5-mlx-q8/vae_decoder_av.safetensors	834306032	9a2c5fc6b8cd6349188d0d8295223f9ed70ea1362ed3f94e9dab10d991db9268
evidence/video/weights/ltx-2.5-mlx-q8/vae_decoder_conv.safetensors	814351176	c81bc87c8739fbcafb8c33c66b8351ef5232f3a66ea347914f85619d67b206b5
evidence/video/weights/ltx-2.5-mlx-q8/vae_encoder_av.safetensors	637886994	5d627fb2c2e6e958fe5bf4b36ca05ea6a54d9db469f8f2b228925c895cdbcd96
evidence/video/weights/ltx-2.5-mlx-q8/vae_encoder_conv.safetensors	637887026	5e1be85f6d31ec059853077101ff673fd6c37f3057194432a8b6f1117e2795fd
evidence/video/weights/ltx-2.5-mlx-q8/vocoder.safetensors	258315824	da8635f84dc97d35aad860810ca86a2fad8e5f4df8073fff23a4d5d5043ea506
```

```text rec-acestep-1.5
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/added_tokens.json	707	c0284b582e14987fbd3d5a2cb2bd139084371ed9acbae488829a1c900833c680
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/chat_template.jinja	4116	87a2728cb8dc9fe424d624542f6060ec05a1d285ebbec578bb078900e33396b5
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/config.json	1359	bb23c1607cfe059a58d8f0196cf1cebb52082b1056b8e358a579da80a5759420
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/merges.txt	1671853	8831e4f1a044471340f7c0a83d7bd71306a5b867e95fd870f74d0c5308a904d5
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/model.safetensors	1191586416	0437e45c94563b09e13cb7a64478fc406947a93cb34a7e05870fc8dcd48e23fd
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/special_tokens_map.json	613	76862e765266b85aa9459767e33cbaf13970f327a0e88d1c65846c2ddd3a1ecd
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/tokenizer.json	11423705	def76fb086971c7867b829c23a26261e38d9d74e02139253b38aeb9df8b4b50a
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/tokenizer_config.json	5404	443bfa629eb16387a12edbf92a76f6a6f10b2af3b53d87ba1550adfcf45f7fa0
evidence/music/weights/checkpoints/Qwen3-Embedding-0.6B/vocab.json	2776833	ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/added_tokens.json	2217787	db08b66a515fb5d6acca0b3492d25bb44e0deda6241fc1113ac0679d40558c48
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/chat_template.jinja	4168	a55ee1b1660128b7098723e0abcd92caa0788061051c62d51cbe87d9cf1974d8
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/config.json	1385	73515ca4bfd86a5b56f28bf680311d1911e159c85d7f7ceb2188e310007c9010
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/merges.txt	1671853	8831e4f1a044471340f7c0a83d7bd71306a5b867e95fd870f74d0c5308a904d5
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/model.safetensors	3708521528	f161689da73e5ecefa28ff780d51c2d92a00f056d021d7933c779ed5c6cd7db8
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/special_tokens_map.json	1824199	76e233bfc357b0b03d7b6e6ba8e799244f358552575a7cdadb78d3d19106b298
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/tokenizer.json	24321939	35af56c3f5cb3ea2cc578aa28a8937770981d504f183ac5c8c38baf4bbd4af4d
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/tokenizer_config.json	14072925	6cd70cdd89425971794f5235562edcc608b0629a6c4686ae51a8b8c8b8ba5e95
evidence/music/weights/checkpoints/acestep-5Hz-lm-1.7B/vocab.json	2776833	ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910
evidence/music/weights/checkpoints/acestep-v15-turbo/config.json	1968	74745ff704ea49164c3d2d1c99fc0670f3fc635a869f0aec2d1311e6a52d400a
evidence/music/weights/checkpoints/acestep-v15-turbo/configuration_acestep_v15.py	212	5f15aa79fe793bba3c00b6992dd193a269954950603d5031ecd7703b0fa69da1
evidence/music/weights/checkpoints/acestep-v15-turbo/model.safetensors	4787825604	3f6e0797fad420a39bd33979eb6e840e30989e34a3794e843d23b60ec6e422d7
evidence/music/weights/checkpoints/acestep-v15-turbo/modeling_acestep_v15_turbo.py	108712	71b22e01b490bd9e149e4c0c5da2e1f512126f3ab3316e0ae97779af84d19512
evidence/music/weights/checkpoints/acestep-v15-turbo/silence_latent.pt	3841215	a778e9dd942f5e8b2c09c55370782d318834432b03dabbcdf70e6ed49ad6358b
evidence/music/weights/checkpoints/config.json	1968	74745ff704ea49164c3d2d1c99fc0670f3fc635a869f0aec2d1311e6a52d400a
evidence/music/weights/checkpoints/vae/config.json	425	14e019904df567f26df750317a70e2bd08f9f8f3c40ff4a24c97d1cd3f20ccd2
evidence/music/weights/checkpoints/vae/diffusion_pytorch_model.safetensors	337431388	da17edb604c40deaf09e9b24974e590d1ca83a374070e5d0884cfa4bed9a99b0
```

```text rec-flux2-klein-4b-q4
runtime/models/image/flux2-klein-4b-q4/.gitattributes	1580	caf3ca02d5e883f643e939cbed54f94237f94c171797f0dfea5e25c7e33315b3
runtime/models/image/flux2-klein-4b-q4/README.md	2948	eb0e4b2314ba76cd0b02e03fa4c764d0fafd613122b0ead27c3370f87dcfbabe
runtime/models/image/flux2-klein-4b-q4/text_encoder/0.safetensors	2135435237	e59ed2b6825cb8ae3d0ba1e8a43575a565d465ce4518b7d79d28020b19b639cd
runtime/models/image/flux2-klein-4b-q4/text_encoder/1.safetensors	127582075	edbdea3187bc4a0ad0e1ecb7152da8e6b344669413d9e45be5e7a2244f398ee3
runtime/models/image/flux2-klein-4b-q4/text_encoder/model.safetensors.index.json	51332	7dc8598806b8bbdb0b87b9dc445ac7cf49d7acc42ae333bd0bc0252e46081ed9
runtime/models/image/flux2-klein-4b-q4/tokenizer/chat_template.jinja	4168	a55ee1b1660128b7098723e0abcd92caa0788061051c62d51cbe87d9cf1974d8
runtime/models/image/flux2-klein-4b-q4/tokenizer/tokenizer.json	11422650	be75606093db2094d7cd20f3c2f385c212750648bd6ea4fb2bf507a6a4c55506
runtime/models/image/flux2-klein-4b-q4/tokenizer/tokenizer_config.json	376	779410a34a98fb2c6c925a1be6f24d632f1723473161b037f6676eb6c04886c6
runtime/models/image/flux2-klein-4b-q4/transformer/0.safetensors	2145323769	36796395e3946496f3e118f26fe22594b1d7d871342a59dd7824349d91c08266
runtime/models/image/flux2-klein-4b-q4/transformer/1.safetensors	34727728	9730ae148ca4f5ffc62860748b849a70987f0b7301588248bd98a2af9bc15070
runtime/models/image/flux2-klein-4b-q4/transformer/model.safetensors.index.json	26908	dbdecbf3a957b37d15bd943b956dbb25aa648a01df363e7dd5ebbe5ce941358d
runtime/models/image/flux2-klein-4b-q4/vae/0.safetensors	165107888	688ae0c3d2e93573ce8a6d3561d793cf6de5a4207b2e128cad6cd0d71e43b10f
runtime/models/image/flux2-klein-4b-q4/vae/model.safetensors.index.json	17547	e13e551dabf8c088c8b3c6f52fca3f9e64ead5c42dd592586c7a1f868607afa4
```

```text rec-z-image-turbo-q4
runtime/models/image/z-image-turbo-q4/.gitattributes	1580	caf3ca02d5e883f643e939cbed54f94237f94c171797f0dfea5e25c7e33315b3
runtime/models/image/z-image-turbo-q4/README.md	2893	1b4ec1e3e5087d87bb6c98c0585a2fb581490a1a5238740dec9a0938901184dc
runtime/models/image/z-image-turbo-q4/text_encoder/0.safetensors	2135435241	ecf4b7e89098b92e79e8910ff6ddef8e7fbc1c5d6dffc930faf903bde06c9d07
runtime/models/image/z-image-turbo-q4/text_encoder/1.safetensors	127582075	8b32bbec7881a83ca6f9de71c131c20881447e31f1d46cebb2d3720591026be8
runtime/models/image/z-image-turbo-q4/text_encoder/model.safetensors.index.json	51332	0beda6f2b898d2aacce9f9adfa2708b9b8afb55e88f222bb68c9b7c64c6be741
runtime/models/image/z-image-turbo-q4/tokenizer/chat_template.jinja	4168	a55ee1b1660128b7098723e0abcd92caa0788061051c62d51cbe87d9cf1974d8
runtime/models/image/z-image-turbo-q4/tokenizer/tokenizer.json	11422650	be75606093db2094d7cd20f3c2f385c212750648bd6ea4fb2bf507a6a4c55506
runtime/models/image/z-image-turbo-q4/tokenizer/tokenizer_config.json	692	1cc816812993bff176eb4f7495433b736f06fba9b6e7b05cac7b4a1780650c95
runtime/models/image/z-image-turbo-q4/transformer/0.safetensors	2140225820	6dd1c55ab672d2148171b13b9c6e719465aecf12743ccb6d97d5ee1978f7e9ba
runtime/models/image/z-image-turbo-q4/transformer/1.safetensors	1323528823	135062103c799495abe92f9966b163f39498b590a2244954679c0d709acb8b61
runtime/models/image/z-image-turbo-q4/transformer/model.safetensors.index.json	61606	0df7a81a99805452f75e45a9887b1d5fcb9fd99dca8da23878f242abdb708f5e
runtime/models/image/z-image-turbo-q4/vae/0.safetensors	164654177	531f8197f218382e2f5d300bee1a0b42edbc50ad7f181e37e994b9d1ca471a58
runtime/models/image/z-image-turbo-q4/vae/model.safetensors.index.json	17378	ba128a93e6b3c2272c89d77a9df440d22b5ab558855884fc7cd02d1392c617bb
```

## 怎么核对

读本文件里的记录，对 `build/` 下每个文件重算大小与 sha256，与记录逐行比对。只读，约 130 GB 读盘，几分钟。

````bash
R=~/projects/local-models
N=$R/docs/models.md
for tag in ltx-2.3-mlx-q8 gemma-3-12b-it-4bit ltx-2.5-mlx-q8 acestep-1.5 flux2-klein-4b-q4 z-image-turbo-q4; do
  diff <(awk -v t="```text rec-"tag '$0 == t { f = 1; next } /^```$/ { f = 0 } f' "$N") <(
    awk -v t="```text rec-"tag '$0 == t { f = 1; next } /^```$/ { f = 0 } f' "$N" |
      while IFS=$'\t' read -r p s h; do
        f="$R/build/$p"
        if [ ! -f "$f" ]; then echo "missing $p"; continue; fi
        printf '%s\t%s\t%s\n' "$p" "$(stat -f %z "$f")" "$(shasum -a 256 "$f" | cut -d' ' -f1)"
      done
  ) >/dev/null && echo "$tag matches" || echo "$tag DIFFERS"
done
````

只比对记录里列出的文件。包里多出的文件不会报，所以下载或替换权重之后要重新生成该包的记录块，再跑上面的命令。

## 改了什么之后

- 新下载或换版本：更新对应包的 revision 与记录块，在同一提交里改，再跑一遍核对。
- 文件对不上：先停用这个包。`missing` 是缺文件，`size` 或哈希变化是截断或内容变了；缺文件用 `hf download <仓库> --revision <commit> --local-dir <目录>` 补回。
- 图像两包由 mflux 的 `--local-dir` 下载，不写 HF 快照；目录里 `.cache/huggingface/download/*.metadata` 的第二行是上游 etag，可用来复核本地文件是否仍是下载时的那一份。
