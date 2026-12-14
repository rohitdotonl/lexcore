"""Reviewed imported placements keyed by headword and part of speech.

Rows contain the old sense ID, example digest and destination ID. None omits
a misleading placement. Gloss exclusions use the sense ID and exact text digest.
"""

LINKS = {
    ('ablaze', 'adv'): (
        ('48e1ea34784b395ac6e9f454', '4cc4b23a74a58c7efa1802e6', 'fa55b97a2b1100ec28088ea8'),
    ),
    ('abuse', 'verb'): (
        ('f8da9e8d8aa2588ab7488547', 'e67b5eabadfbd67dc31a73af', None),
    ),
    ('accord', 'noun'): (
        ('4753d8d3eb5ac485c360ed48', '03176dca67f7c81a8500d2a4', '43490939a685461f9214eab4'),
    ),
    ('acknowledge', 'verb'): (
        ('a1a7a70424a3f865d8835487', '6345fc73e0a8fbf57c0d4e8e', '1b42491097c2b93e98abffe7'),
    ),
    ('advance', 'noun'): (
        ('80f4eea1e40a3b9c547efe58', 'a3bab766927f36c6263609e9', None),
    ),
    ('advance', 'verb'): (
        ('cba296834ad6416460422663', '51aa8bcf8f94ae6b6780ede7', '42827dbf376c725db9fbaa77'),
        ('cba296834ad6416460422663', '6f9f0c13aa7e0e15cb3ca11c', 'a35ec1727aec2064d5676ade'),
        ('cba296834ad6416460422663', 'bca929e087eaa181c1d23758', 'a35ec1727aec2064d5676ade'),
    ),
    ('aggravate', 'verb'): (
        ('3c7fa03a57476df1a5bfabef', '6fc236adb5f5ee8c36eb7c83', 'fd0f789ba1f80016feeb2d8e'),
        ('3c7fa03a57476df1a5bfabef', 'ed6f1fa8db6e48f6ed090eba', 'fd0f789ba1f80016feeb2d8e'),
    ),
    ('amphibious', 'adj'): (
        ('65e60983bbfe0709569fb901', '5e76042fe088f73f709506f0', '65d47b0362538798be595832'),
    ),
    ('anniversary', 'noun'): (
        ('d58e7c00f6f6fd87cffcaae7', '256dcf07ce61355805a6fd5f', 'abda09bd801d59dde0a3d551'),
    ),
    ('apricot', 'noun'): (
        ('f5addc75991a26f276d31636', 'c25f533309582e70afe024da', '8e84812f970718a990114615'),
    ),
    ('armor', 'noun'): (
        ('8be6b365b2ea92211a5338f2', '6c8ae5e5353ffb15a2c9f1c1', '3a3feee70f9563cd26c8ef75'),
    ),
    ('army', 'noun'): (
        ('2b307fc069e6449f27a0a358', 'c6ac203adb532b5f7f909cd6', '38265d2e611565e4b7c2a747'),
    ),
    ('art', 'noun'): (
        ('5fd967967000eb6c94810b0f', '20d7ba5478bd31a0b3c0ede3', '18cd8aff89a361820f85fc34'),
    ),
    ('articulate', 'adj'): (
        ('fb0a261a4b32c26dc9813e78', '4b80c64a03e049df60a36944', '343c3c64ea31229c63a2fe18'),
    ),
    ('athletic', 'adj'): (
        ('ef6887c027810b131f06dc5f', '434f42b8d7de3e3408b23425', 'ecead94ef2c520c5853ea57d'),
    ),
    ('atom', 'noun'): (
        ('cde44882d38de511a35687f6', '9ee4238e76863b4da7cd7000', '678c94a8951b1653f607998c'),
    ),
    ('backbone', 'noun'): (
        ('1b66ae25db0954b0e324a5e5', 'fb2f3fd722344f43e613d4f3', 'e1a77bb35243ef71f7db92dc'),
    ),
    ('ballot', 'noun'): (
        ('54895f1658c87ae7f6d890ec', '34488844ba420e43aeb9fb77', '4625f015eea58016bb850afe'),
    ),
    ('band', 'noun'): (
        ('e08e560d18c33c9507029505', '7b91054a60eb49ff92548f57', 'c9fc0eb34bf3768a2a47e81b'),
    ),
    ('bear', 'noun'): (
        ('9da0a350ad46ef28c639efd9', '3c8a0b2360f199ed73f5763e', '2e3cbf6e3453d62148b2ded5'),
        ('9da0a350ad46ef28c639efd9', '5c6a1e57d0530cf6cde4d644', '2e3cbf6e3453d62148b2ded5'),
    ),
    ('beauty', 'noun'): (
        ('6a156eef69dd98c16c71af86', '303fd0d532d0ae5110da2de8', '2f55a05d2e092ad1c6db89bb'),
    ),
    ('bend', 'verb'): (
        ('3e7305cda7aac285d1f31528', 'bdea2ace4c0b4851f9aeba3b', '8e9b0a709a5735280be7ccdf'),
    ),
    ('bill', 'noun'): (
        ('edd9f6f1d280d089117d39da', 'eeec0cdb1291c32cd06c07f7', '61b62004167d492ca595cf03'),
    ),
    ('binary', 'adj'): (
        ('93146d2ea4692cd628f48247', '84c77daa10850cfd95da1782', 'c2025134220760ce16e74563'),
    ),
    ('bind', 'noun'): (
        ('052861947edff2c9a0ded8ec', 'd04a86f5a56889a3aba25d16', 'a56c5f9c3de0baf73a142707'),
    ),
    ('bit', 'noun'): (
        ('5f143921a125d47a15bead50', 'f0c8c1d55fdaf8841d404f58', None),
    ),
    ('black', 'adj'): (
        ('3bca7c3c078eede05162866d', '546fb07a5443c3d8189759e8', '624d95ff6b1fbac31759e4e8'),
        ('3bca7c3c078eede05162866d', 'dcef9cc805970062599787dc', '624d95ff6b1fbac31759e4e8'),
    ),
    ('bladder', 'noun'): (
        ('9db88b0ef5e849635ac01cf5', '04099c39a457864ddbc8ae54', '30856871c90180568e6bfa45'),
    ),
    ('blast', 'verb'): (
        ('59f9416c62e2980d695b883b', '21b5629b29c9f4ddc583bd99', 'efb7c4355011e044dd6b3b9c'),
        ('bb04b8171c7c85af78d74b42', '21b5629b29c9f4ddc583bd99', 'efb7c4355011e044dd6b3b9c'),
    ),
    ('blockage', 'noun'): (
        ('e0070306fbbb28837ef6bcd0', 'e62c7e7172293f722c90ff09', '7edc224f460ed8b2eac4695d'),
    ),
    ('blot', 'verb'): (
        ('76350587557d5010338ed450', '442efd791440e83dc6e4999b', None),
    ),
    ('board', 'noun'): (
        ('d820e6d9a29d15f76a201ab8', '130ca6d6da397b476ca08a8d', None),
        ('d820e6d9a29d15f76a201ab8', '4162a76e3436b840af13a41a', 'a7aeedf8a0d1a4049e3ca572'),
        ('d820e6d9a29d15f76a201ab8', '7cbb35388054fc36ddabf281', None),
    ),
    ('body', 'noun'): (
        ('2907bbc78dc72ecd9e7ebf72', 'c4fcffed04ad2963e6fb7e53', '1a2c36ae843277427970c772'),
    ),
    ('bonnet', 'noun'): (
        ('617dac4e7d8c394462a382a5', '66b32c9106bfc40652b24af5', 'd60df7b4a586b6d4c6bd5035'),
        ('617dac4e7d8c394462a382a5', '896bf21c5c75559a1956ea89', '997f399a9186bd0a720b5637'),
    ),
    ('borrow', 'verb'): (
        ('7d2dc51240d69cbc3be9bd22', 'ad65346ddb28bb517035930c', '1b5d3d554e616678ebc3d33e'),
        ('7d2dc51240d69cbc3be9bd22', 'e1ff2633924b9b5206185c8f', '1b5d3d554e616678ebc3d33e'),
        ('97f5cad8dc6c43602d380298', '5d58b943c9a87a1c303b501c', '668e41895e1736212800fd32'),
        ('97f5cad8dc6c43602d380298', 'b1956589d4d4d719715da380', None),
    ),
    ('bottom', 'noun'): (
        ('0d076bc20654155c75f14150', '04c2a02c17ba2318819570df', '2d46071f58256c72d8ba096b'),
        ('94f26ca2c4fa32933810da17', '593b53bf18ee127c2bc3c502', '0d076bc20654155c75f14150'),
        ('94f26ca2c4fa32933810da17', '8730e272c9a0f11e53c6a742', '0d076bc20654155c75f14150'),
        ('94f26ca2c4fa32933810da17', 'a607458d41b09d5257528f82', '2d46071f58256c72d8ba096b'),
        ('94f26ca2c4fa32933810da17', 'a698b4450c934eff5c5a7828', None),
        ('94f26ca2c4fa32933810da17', 'b5b2303fb1b3cbaa25fad946', '0d076bc20654155c75f14150'),
    ),
    ('brighten', 'verb'): (
        ('2deccfe33507b9b8fe0c6938', 'c21af54fdf0f90048ea2ae1a', '82d4e1e3479f9c26307cca7d'),
    ),
    ('bristle', 'verb'): (
        ('1ac0a581053023f9acbd522b', '2247894402bb64b9d71868d8', '7ad07e18fc12a70b0b4082b5'),
    ),
    ('broaden', 'verb'): (
        ('b6e1f0a45f7fd2f489147578', 'eb4729aceb1ebf3f7b856133', '5794d789c478a3001ecddf64'),
    ),
    ('brownie', 'noun'): (
        ('cb7a233827ab8d8fc02f31ac', 'ca16dc13a138ca474b872317', None),
    ),
    ('bud', 'noun'): (
        ('098a65067b4350e3691c938e', 'd5029d1cf88303b627ebcf09', '920d38fea45dc7c4d9999b6b'),
    ),
    ('bug', 'noun'): (
        ('c0534ee34e5a4ec820c36c40', 'a74cb1f3d30eaa5c8ca72438', '0bd9c34d14f272169c96fe18'),
    ),
    ('calculator', 'noun'): (
        ('bec03ea450f14ca70d52cb81', '8a8387d85c1012c9cb2fa85c', '8cbb25c91c7c588453249203'),
    ),
    ('canvas', 'noun'): (
        ('bc252c8f9e0e041e7fb0d8ad', '02bb4c82dd51e2005575e293', '139b61510b2686ee4e3a9ff4'),
    ),
    ('capitalist', 'adj'): (
        ('e7aa99cc8af7698b2694d220', 'cf2c5df62ae58050e7724df7', '71faeef42a98a7bdd66ed5ff'),
    ),
    ('capture', 'verb'): (
        ('c3f0322f6da72fce65be301b', '7711d30010f8a395cf09d5e6', '0285c4e6a1d293407e0698d6'),
    ),
    ('car', 'noun'): (
        ('ddbc7bb6a6d248fa95c9ceac', '1aacb6fca5aa47a20f89eae3', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', '54f2e08d82db46b0ac1a516f', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', '575465ded909309b855d3c92', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', '66372227d9ac35cbc4122a13', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', '706928945cf9e3d7c4bfa371', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', '98b3b23c51f76f3bbf9cbb2e', '874e1cdb100d51bab755eb2a'),
        ('ddbc7bb6a6d248fa95c9ceac', 'fe7574e0b0c4093336144b98', '874e1cdb100d51bab755eb2a'),
    ),
    ('card', 'noun'): (
        ('2792afc0756062eb4ce3e52e', '2e71dd19371b35abc2e4d02e', '09c827258d3f172a2d9657cf'),
        ('2792afc0756062eb4ce3e52e', '60b09467305af551b6d632ff', '2ec2dabed9dbcaab9c080fa8'),
    ),
    ('caretaker', 'noun'): (
        ('964d3c7d1731eeb69aebd057', 'e1ea3734cbc98d63117f334a', '45673504cf06ab6b8be86da1'),
    ),
    ('chili', 'noun'): (
        ('623d8b9903175feb2c29ce6a', 'e521bf1f4055d9d7bf94cf16', '8297c55dd1fcbf0800f2eef4'),
    ),
    ('chimney', 'noun'): (
        ('4b37bc420776d1f5ac1b384f', '4726243728595bbcb7acb568', 'f469118edc442a4a90f6a945'),
    ),
    ('church', 'noun'): (
        ('89ad07461e8e94c308212533', '41a1d29a52471115568b77f9', '35a7b6327b9501ef1a4b4cda'),
        ('a3900ebb830bcc8eb3d80d62', '5709ab70afc271f670edcd27', '4cb627fe1376b42e030edc96'),
    ),
    ('circle', 'verb'): (
        ('80c690535148db4bd3d65932', '9e50574c733c1d043d6d50d6', 'c2092e1fd395463b005537fd'),
    ),
    ('citrus', 'noun'): (
        ('8b26a62642c6c136f7d1c0e7', '27aceaf32a997f6934281fe8', 'cfcb01b1c4bf6ead6947acc5'),
    ),
    ('civil', 'adj'): (
        ('ede333879d52d92375f9fb25', '6aae48e5bd5440832d2a6646', '54df7500b1d777cf641802a1'),
    ),
    ('clean', 'adj'): (
        ('dee74d2c48b2e22797e27dd0', 'd2a61925f4f526571fe23099', 'f5645fbd6de2d434dc876974'),
    ),
    ('click', 'verb'): (
        ('ef6dff874ba34b76e7a51f9b', '81a0e92de22a125f7dd23c3e', 'b6cc44e231d85df9e78d4a9e'),
    ),
    ('climb', 'verb'): (
        ('d99ccfdad800a13690125308', 'ef24f77ddc1c28d8f757f9d4', '171311f8bc59a97faf2a075d'),
    ),
    ('coarse', 'adj'): (
        ('c89ec3c883702a77807572b8', '13561ba225d94a9abdbc6e3b', '5f674b3d0e30e82ff7b97c80'),
    ),
    ('code', 'noun'): (
        ('f3fd4dc35b982319f96ff5f3', 'ddac8af67876cd713807bead', 'ecdd4ff2a5aec591f39d1cfc'),
    ),
    ('cohesion', 'noun'): (
        ('5fb4d786f3fa249eb223d2df', 'e49c3f9417e148d8e0413bd2', '1ba7cc4d5b674b642639da46'),
    ),
    ('collar', 'noun'): (
        ('920f157d3d59a673b4990d4c', 'b1fdc5f9a2dc1113f4d3c0be', '956a2aa5cc9aac162d908de3'),
    ),
    ('collocation', 'noun'): (
        ('bcd84b164d67384ecfa403e7', 'ccda6bb1fa25b2b85d4539b4', '6c915838a63b2d9adc0c6ac4'),
    ),
    ('colored', 'adj'): (
        ('c95a0821981a3ba88c13a7a9', 'a71a0c7a2801b9ca4a087393', None),
    ),
    ('command', 'verb'): (
        ('cbd1f88b883706cc7e751865', '8e2f8ea4d2bba4fea58cf84e', '8ea0f977de00cabdbdd31d16'),
    ),
    ('commentary', 'noun'): (
        ('78cc594cd2a8af9318a7d022', 'bc95d40d55ecd3950dcc34e7', '5fb340dc5ac8b2ac42e36dab'),
    ),
    ('complement', 'noun'): (
        ('2df24377a77b7f48b57e3441', '06c95a329e24300f95a48b18', '94c1b9646b47054291a4ea21'),
    ),
    ('condense', 'verb'): (
        ('6a8ffab73bccae67510ed83c', '4b91ee343cf93426f4ea6fdf', '269ceb1eb8f7a603c7cdc5c5'),
    ),
    ('consonant', 'noun'): (
        ('f7a76b13210baf24dda7a224', 'daa755d5fd7c719908749599', '7989678c3c5f8af1e84d453e'),
    ),
    ('cooking', 'noun'): (
        ('fd10313be31c1feb221fe475', '7f16ada6042199361408ec2e', '9ae6f0c68fe78d38992e5738'),
    ),
    ('cord', 'noun'): (
        ('b7c34763dfe1751d107dda76', '51fa4e791189e28ce01c0aec', 'c63152f3f6be1e17b2b05732'),
    ),
    ('corner', 'noun'): (
        ('581ad5583a60c451460716f0', '6962631c8d7486d2098cd02d', 'ce10c85a2297050bdab41bb6'),
    ),
    ('cotton', 'noun'): (
        ('83b57993a382f482dca34351', '7087da61f030b504c7b17221', 'e5b2f5600fdf707b39bc9ca8'),
    ),
    ('countdown', 'noun'): (
        ('3964eea9a18ca93395725f74', 'f96d2a8c294f1a93d4594aaf', '548ca384445763088b58491e'),
    ),
    ('couple', 'noun'): (
        ('5a575cb0e544a316550c7893', '86027fc661a4fface718fb50', 'c94e59e85c3da1425d9acd31'),
    ),
    ('cremate', 'verb'): (
        ('59eb9fcc6bfec601b0f3999e', 'c38777172933b1fd86ebdf67', '713898680279f66b76ca1a45'),
    ),
    ('cripple', 'verb'): (
        ('6479daffdfb2ece012ae0c39', '5d5baf254f8d845ba84dfbdd', 'ff583573f2cfe91d88930fd8'),
    ),
    ('crumb', 'noun'): (
        ('b5c3df20657fba7afb7363ec', 'db24118a351a444a33461779', 'adb5be46817470f6925fc140'),
    ),
    ('dairy', 'noun'): (
        ('a94744609d5a4d4c8b205323', 'a583c4371b24869ea77ba7f8', None),
        ('a94744609d5a4d4c8b205323', 'a5d62d395c0ba11e3193735b', '0d3eada9bdbbae3ec12ed1fd'),
    ),
    ('dashboard', 'noun'): (
        ('9fbea3c0dbef26f32ca61d87', '9b95aed1d14eb9b0858fae82', '4bb0d8da78340ac17e1accaa'),
    ),
    ('date', 'noun'): (
        ('a98e1c2e8bf10dafe4ce304c', '8fded4d036c5588b3ad44bf3', 'e7ee0383b3f3b8efc55397cd'),
        ('a98e1c2e8bf10dafe4ce304c', 'a79c061b6a45a62f0c157f4e', 'e7ee0383b3f3b8efc55397cd'),
        ('a98e1c2e8bf10dafe4ce304c', 'c4954b152fb9a4cd4ca015c9', 'f34ea9d623e3b52ee952bff0'),
    ),
    ('dear', 'adj'): (
        ('39ce9ce924f39cccfee35016', '5f4fc7dfab1930873c8e2cf3', '9e3cb2e5fa71c817b624e872'),
    ),
    ('delegate', 'noun'): (
        ('b98c23c142fb79ab639ff909', 'a6d7ddf9630b8702c794bf8a', 'd07a29ecedaf8e9a47694d4f'),
    ),
    ('devalue', 'verb'): (
        ('babe55093156d74a0361a603', '5d44cd66f28e176028eaccd5', '7a7263855ac31c3a12602c1a'),
    ),
    ('development', 'noun'): (
        ('3c2c6c5cc2f7b8d65a307dc5', '30e776338bd8a0b4ad9e7ee5', '877c456397db636ad5637816'),
    ),
    ('discredit', 'verb'): (
        ('4af78a800e81d2a63e5d2b26', '02ef16b5970f9608ab5ad441', '27d03ae8169addaa3e65c5ee'),
    ),
    ('disorder', 'noun'): (
        ('96181063e5757bac330721ab', '8ede66f7941ee17e2b08b6f9', 'f6a9f94a8a37a3ddc5c39bef'),
    ),
    ('division', 'noun'): (
        ('0972446c4a6f7a41d13b0c3f', '7bea88baeaa16b0c5b6f9db5', None),
    ),
    ('do', 'verb'): (
        ('147dc399d0e3ea4b0e0f2f29', '275da3bcf201d2b7a19210d8', None),
    ),
    ('drop', 'noun'): (
        ('a9872fc6aa551b8e4c0f1d2c', 'cbc056c37bb76a481ba1f64b', 'a6404dd9b3f52490c1e5a57e'),
    ),
    ('dwarf', 'noun'): (
        ('2ceee9b7f149f26a66cadc13', 'c9527d480befa59a8c37f1db', '01a02f38ec21585c24659ff6'),
    ),
    ('dynasty', 'noun'): (
        ('a182ebf5ae100394b7f22a26', '0c91327427c61800cc8fdf99', 'b379473210827a19520767fd'),
    ),
    ('ease', 'verb'): (
        ('18618ed628230c0fe3105ba4', 'fba497281c047f2acaf61314', 'feeca0de3d89399cb73ca231'),
    ),
    ('eat', 'verb'): (
        ('c119683ea06bcdda62d23f70', '35435df092ba88904468d03e', None),
    ),
    ('editor', 'noun'): (
        ('1932aa9c070ba7688f71381c', 'b9230a0bcad95373262686ed', 'a3aa409c191b44f1d32bccb2'),
    ),
    ('either', 'det'): (
        ('d11c36ee2ef49952217f065b', 'a90dd449513399df5856245b', '313e5f576617e40d6166aeef'),
    ),
    ('ejaculation', 'noun'): (
        ('07d1c36957bb8056a2e4b91c', '943ab58a3457b7dc92b403da', None),
    ),
    ('elder', 'noun'): (
        ('eb78c31064edd1742a35b311', 'aaa207a259b9186d2a64f6be', 'aee1f032b0a029b37685f307'),
    ),
    ('email', 'noun'): (
        ('a6b62baa394d239d077c3f85', '854781ff42a71add02aaec35', 'ba2c9994626c65a52e20e876'),
    ),
    ('erase', 'verb'): (
        ('3e8d29d19900211c8f9506a5', '8d2f0dec19e35cba28598067', '9065a413785b0f7d45c72d16'),
    ),
    ('euphemism', 'noun'): (
        ('db9e6560a8853a0587293d65', '9e850ffa80c5270e347004ec', '20e55b33856f322953b11a36'),
    ),
    ('evolution', 'noun'): (
        ('0b9f4a7f4bf11d20e7e9b0d3', '7e708989428260b783718eb2', '947db41454c87bdd95915068'),
    ),
    ('evolve', 'verb'): (
        ('aba77dac4b6b02bd1a965e74', '18713087800fccc26a3d6f51', 'e999ce95947ab63077792645'),
    ),
    ('face', 'verb'): (
        ('ac020484eff5401dde6f8c4c', '3d67cf221c1015fdd37862ec', '21398bc15d4c0c5bc4b730b0'),
        ('ac020484eff5401dde6f8c4c', 'd8a09e6af916469d1d8f2ae7', '21398bc15d4c0c5bc4b730b0'),
        ('b328defad7376549e6de31f7', '3d67cf221c1015fdd37862ec', '21398bc15d4c0c5bc4b730b0'),
        ('b328defad7376549e6de31f7', 'd8a09e6af916469d1d8f2ae7', '21398bc15d4c0c5bc4b730b0'),
    ),
    ('fair', 'noun'): (
        ('29633447b0ca66269c0ecb4b', '061c17d8c970d7b8b382b69b', 'f13b9a1421541a11cacce844'),
    ),
    ('family', 'noun'): (
        ('3af09e50c57cf12cb58edc92', 'a89db261ba5326ec695aaecb', 'df3a715f3aa774e60f788fdb'),
    ),
    ('fast', 'adj'): (
        ('0ef4e996b5388e1fb8e9e440', '23795e59ecd73163c2f805b1', None),
    ),
    ('fat', 'adj'): (
        ('e5f44528d4408c67fb4a6cd8', 'fb43499c5161dff15ca2555a', 'a012f3cf826012ce462d7058'),
    ),
    ('fatten', 'verb'): (
        ('4a365f977d57f40647b125f0', 'ce34f7d68db8a315fb62ac3f', '7d1dafd8297c018dd21e4c9f'),
    ),
    ('female', 'noun'): (
        ('d7ab3c77b2f5b707bb995b09', 'ba7bc820f54c16344255ca38', '72f4cf52c0c2fd01d2966792'),
    ),
    ('first', 'adj'): (
        ('55edcd00b8e197ea06403fc7', '2d0663d237fc9fb18e752a6e', None),
    ),
    ('flip', 'verb'): (
        ('7681ee26db04b7b487d75822', 'a8805b363489295c9e9afbd7', None),
    ),
    ('foil', 'noun'): (
        ('28d012ee2314aff69651b64e', 'cb70dff28362ed80db74be7e', '4899d6f914bfc9630459f5df'),
    ),
    ('foremost', 'adj'): (
        ('2fd425600648ad4fac05512b', '19e3664825797ad43adff133', 'd7449f7d073a40440a9c04aa'),
    ),
    ('forfeit', 'verb'): (
        ('884eebe68074d3b28c6adb48', '05c67faa909a53af441b49ce', '668af22a2d8e010293f7ae54'),
    ),
    ('fork', 'noun'): (
        ('62d1133f4113c54cfc29f055', '2e1bf979f3d334dbb45de3e8', '5c05dfd480744f608153e194'),
    ),
    ('fortunate', 'adj'): (
        ('5b03f9badb01f08b924a18a6', 'a44ef0cd686519fb1d2cb59c', '18befbe3c08e56ab22a7d3cb'),
    ),
    ('fortune', 'noun'): (
        ('a97d67893e191752a849df4f', 'be6e283e2ec3a4729cb24a3a', 'eb38ac7e611ae2d18453d675'),
    ),
    ('gas', 'noun'): (
        ('a755311f9c99d1338be32ceb', '07316eef1d8a81b88e813621', 'be0ef85355903a09e3d6462e'),
    ),
    ('gay', 'adj'): (
        ('e025f385db7001ac37dcb88f', '1ffbd5f380aca9e989a12905', '823a28a1bbf33963b138877e'),
    ),
    ('glyph', 'noun'): (
        ('7bb727b6442329deaef32cf8', 'e911354da405a73894086e6d', '8f0785578b00d34f6a8ddfee'),
    ),
    ('gob', 'noun'): (
        ('3f394d21aeb16e49bfe57822', 'a9c7e4c19505982c149c152e', 'b890c79cb2e81d0d27d15876'),
    ),
    ('goods', 'noun'): (
        ('508e60a0f8913c01c40cee9b', '0ae6abe039baf1a2a70fbadc', 'eef6b633ab4f89f28d1d9a03'),
    ),
    ('got', 'verb'): (
        ('5a6151f4ac0461103989ef99', '80ba41c59b6ad8111a2d2b55', None),
    ),
    ('grate', 'verb'): (
        ('64e8b2b8ee0102486f353528', 'd3e0ac58a182e53c26f291ca', '25b8a6ec0518e75851fd3787'),
    ),
    ('growth', 'noun'): (
        ('1bad050e9d447519172330a1', 'fd701fffe3272e63d4efcac5', '485e540eba5bc8e3cf8e2f98'),
    ),
    ('hack', 'verb'): (
        ('ff32dd90b11d955ef84d31e8', 'c057b5371b6222e3dbb84aa5', 'c5bcd6333c039bcfeaa73c19'),
    ),
    ('hang', 'verb'): (
        ('6ba19581ffd742d65ca601e9', '09dffa4b39ac06a635d90035', '9df0e916dcaeecf8b088fce8'),
    ),
    ('head', 'noun'): (
        ('2c8191387c9ad7dfa7216887', 'b1bb4dd02cf042c0f297c352', '7a87a2a38f22559198b83a81'),
    ),
    ('heavily', 'adv'): (
        ('493a55a71eaf9c2746d924bc', '094dc5784ec99cace53bfc8d', 'a7e5e41a008f2deb414e5c61'),
        ('493a55a71eaf9c2746d924bc', '16998ebaaf69b17a36b89e7d', 'a7e5e41a008f2deb414e5c61'),
    ),
    ('hedgehog', 'noun'): (
        ('cc3cb9c5abf19e3f14e1f050', '5eaf344a2caea4abe10db9c7', '6ebebf6df302e9b85ae852ea'),
    ),
    ('henna', 'noun'): (
        ('5c07e870ca1ead885877e1b4', '3e9b1897703aa36a5cd9f255', 'b8dc394208ecbbc67e432a51'),
    ),
    ('hereditary', 'adj'): (
        ('a5f461d5ea67556325d0976a', '0b809f46cf342a5c3d27a49d', 'd449283b6d2bfa890c07cebd'),
    ),
    ('homecoming', 'noun'): (
        ('9520947cde0e2623f148486d', '0e00f1fe3400eef4c6ec4e4c', 'ff28a74886822ac1fc1f7406'),
    ),
    ('hum', 'verb'): (
        ('46cd56dd8cb1014cf4eff728', '35e8162b42585f2b425810e0', 'b5e542610b9dc3f14a0281a8'),
    ),
    ('indication', 'noun'): (
        ('e39999932da8870ae6b51545', 'd3e4086cc0b716a6c17255f0', '2ec66089a4699de807ac1c79'),
        ('e39999932da8870ae6b51545', 'fb95888b925fe2f483300c9a', '2ec66089a4699de807ac1c79'),
    ),
    ('initialism', 'noun'): (
        ('11f1f70971070bb44c0acc72', 'f22c3a4321d1427ab645c6c1', 'fe264348ccd14458e63ca46c'),
    ),
    ('integration', 'noun'): (
        ('80fd51a7dde45e9ba7c2dbb0', 'feafc67a7e073ebc3a9fcbde', 'f6a9a5487b00447620cb9d22'),
    ),
    ('interval', 'noun'): (
        ('808a1046a4fa250f5984722f', '6c3498097f5bbe4366e8a532', '74fb4175c3f0ebe6bdd729f6'),
    ),
    ('journal', 'noun'): (
        ('597a7d1fc1debdb3d91bf766', 'f9432e8059f649eb1a88e9cf', 'cf35459f4d960a91250ffd04'),
    ),
    ('king', 'noun'): (
        ('bbc36f964502c08050609b59', '2cff0f6389362f4df5c616f2', '50b3dfab6a1bd3df65fbaa4a'),
    ),
    ('labour', 'noun'): (
        ('ae064d40ee574a94afb8d914', '8a4a30d05b3f5ac227023fcd', None),
    ),
    ('lake', 'noun'): (
        ('3688e1dd9264c501dab7f015', '96dbc382e4360efee0866e69', '1449b00a9acc3d1ea057a6ae'),
    ),
    ('landscape', 'noun'): (
        ('155a313213e3409d4a5303a8', '145219b11060befe84794a68', '10a906c62701c17de5b6e191'),
    ),
    ('lane', 'noun'): (
        ('367137adf56da3ca25087b8d', '00a1867dee6c48bad035e3ac', 'afb08f208f62c8db5ede8a80'),
    ),
    ('later', 'adj'): (
        ('7f0d5617f96c4f7fc319f575', '7f2fdccabcb165af9e2c57a9', 'edd2b6aab0ce7c6150f055a0'),
    ),
    ('latin', 'adj'): (
        ('398ed635b6d2f8760fe0ceca', '705621bf4353d6b37435ece3', None),
    ),
    ('lavish', 'verb'): (
        ('9d4dccae32c0bdb8bda7e13e', 'ceb77deb297d919d0ceb4da7', '1774c80bca83ef233032e8e0'),
    ),
    ('lighten', 'verb'): (
        ('2bbe06289d197e12c71c0de4', 'e84fefa9f9783a5f1c3c8af8', '37b092c2d7a94cbfbec40e63'),
        ('37b092c2d7a94cbfbec40e63', '324abbadb593824fc9701971', 'b743daf07595a6393cc60b2d'),
    ),
    ('line', 'noun'): (
        ('bae2cfc67d74088d03b0b5ec', '677964736f012d9514734156', None),
    ),
    ('link', 'noun'): (
        ('6ea35408821e1e6f667f2ee9', 'c619f6f8608810f93cd83f96', 'aa52bc6f2ab45c3f013a8192'),
    ),
    ('link', 'verb'): (
        ('c0ab2604b320144cd0085d72', '0984153ed3610e02aceb2f46', 'b3dded8b1bb5eddfbf0e1a2d'),
    ),
    ('lip', 'noun'): (
        ('ba0cd794a456f2377731bb55', '3173589999fe51817c4fab36', 'ed3c83f78ff84e033515da86'),
    ),
    ('litter', 'noun'): (
        ('1a52010e9cc96cb8e53ebb11', '75a08a0f02e578e35669d64c', 'c1b82cd252418f7c264b5302'),
    ),
    ('live', 'verb'): (
        ('ce86dd29c8ae1876ff02e859', 'b1264370b2caf7db0992e957', '3ce1d7c6852d9fa8f12ebf28'),
    ),
    ('lodge', 'noun'): (
        ('f6a05557d2b04974ff4dbba1', '31b82e70889ec6c19aef3008', 'fc4c4deaee85a7122b5b2d97'),
    ),
    ('mail', 'noun'): (
        ('c4fec442e238d6aaeab16071', 'a656daece8f00363ce646f50', 'e35afc7470f569213e72f833'),
        ('c4fec442e238d6aaeab16071', 'd2db9fbe5d7bfa0a9faed0c1', '2bdd40f2220a5ae404cd2174'),
    ),
    ('manga', 'noun'): (
        ('75fe9f8f9c1da6621555063a', '4c173eaf13af6e21c2c0c3d2', '7cc7abcabf664a38bc839df2'),
    ),
    ('margin', 'noun'): (
        ('3fbaa293b6a2e52ed413edff', 'c2052a60f0f6a27492f4429b', 'b3a1ba84c57f169de6812708'),
    ),
    ('market', 'noun'): (
        ('47a1082fa49f3b03856fb5a9', '9d48cd6cde65764601cf6d72', 'b721caab86a2870a10b2ba29'),
    ),
    ('material', 'noun'): (
        ('678fb9271edd17c064925984', 'fe0d806011e5879b813b333c', '6aa6f19136b32e9cbc7d01d7'),
    ),
    ('mathematical', 'adj'): (
        ('62f1acdadb30e7825cf3ad86', '69b532c69e5a18af4042c408', '6f9ed8c71654bb47c2c39fc8'),
    ),
    ('millennium', 'noun'): (
        ('e6de80f1db674c4742e9d6e0', '8b0cdd1d97a25e60da0f6393', '962a0238d0634d4d5c6eec73'),
    ),
    ('need', 'verb'): (
        ('1417eb40856a69aaa7186a46', '12402ced0b7c3e34cd686e2e', 'd2dec51d9be03ca8830158f5'),
    ),
    ('net', 'noun'): (
        ('897fbc32b16b32233dccb11d', 'daf114bebe09854600c6723e', 'fb8e9771e00e75280c09cc83'),
        ('897fbc32b16b32233dccb11d', 'e0e6dbd321b1c3e0a1cc70c0', 'a4d3e243f969f2223acef851'),
    ),
    ('noodle', 'noun'): (
        ('96c7550d46a34414a6147d51', '37471c4fad6de2e375f36478', None),
    ),
    ('nuclear', 'adj'): (
        ('53b29d1eb8ba4f700f876c3a', '1c531d0bda65457dbab6324b', '24b58dbea87d93360f122cb5'),
        ('53b29d1eb8ba4f700f876c3a', '2f59500f07922d3a498ebc4d', '8fc88a7f568cdbb875ce45c4'),
    ),
    ('nucleus', 'noun'): (
        ('356a2dae7d85d1a2a603f2c2', '159562d8eb17a42c3fff4550', 'f5da6b78240ae703eb181d96'),
    ),
    ('nugget', 'noun'): (
        ('9c6e44a132e88c3e546f9f1f', '9770655234efd7e7f4550345', '0d86836ea04831aa73934602'),
    ),
    ('oblique', 'adj'): (
        ('c6ac18e82674c971c0a99776', 'e22be1fd194b111d3aafc143', '70acdb3324ed0b06fb6a5fb3'),
    ),
    ('officer', 'noun'): (
        ('c3beeede5917855d1a9ca6bc', '6f979d5b990c2a4adc7b1487', '793eb603bfc49e3c4c274145'),
    ),
    ('old', 'adj'): (
        ('24d705ddd126a65d1a7448d9', 'b94d3a12b101247badda54c2', 'f07d15fc1244c37f838c0389'),
    ),
    ('open', 'adj'): (
        ('fe3e9cb8057f5b233508becc', 'ae35baf7a9fc36b3375d4dde', '035b224b70a303b48c0fa09c'),
    ),
    ('organisation', 'noun'): (
        ('d0943bbd0140d18b4b85e4d4', '6ddd09831c8f0dedd51bac74', '371697628711079562bbc9c8'),
        ('d0943bbd0140d18b4b85e4d4', 'a4357f1c85ea2866c350ca2d', '371697628711079562bbc9c8'),
    ),
    ('organization', 'noun'): (
        ('ef15f3308a3703cb2b2a1352', '8fca7b18bae5d508ddc7d341', '7f9dc80baf497fcdb5d60d4c'),
    ),
    ('orient', 'verb'): (
        ('597aba41934221e2aeffa2a2', '7d43cd7eaad03a60c487af79', '2cc13d762a2d2767226b42df'),
    ),
    ('overlap', 'verb'): (
        ('78a6ad07acd084f9b7936122', '07cfecddf21c27030c59e04f', '9c2793b03bda70a78ebdc02a'),
    ),
    ('pace', 'noun'): (
        ('80fa1d6b2d52d8018fb9f85e', '67426fdbc31cfcd10380247e', '8220990581fa7e0423d3091e'),
    ),
    ('park', 'noun'): (
        ('739a6b6edf80be6abd33228a', '3442fa3e2658c27ea6a02a96', '235f5b8d351cf6ca5d2e0d36'),
    ),
    ('pass', 'verb'): (
        ('412e4a3ae7f03570c4de23c5', '5a6fad10f9781798f2e48a51', 'd0930c61d46e76f412afc72f'),
        ('412e4a3ae7f03570c4de23c5', '7bbb11f6a9c0dcd7f61fa6a6', 'd0930c61d46e76f412afc72f'),
    ),
    ('patronize', 'verb'): (
        ('92f3de06670f21986719d14a', '4a7fb8640a2726280dfdced1', 'bb25c3838e2b86852b37e9cf'),
    ),
    ('penetrating', 'adj'): (
        ('bed7313cdd47d75b27560070', '1bf1a17b60fc2bcdab7152b3', '12655aa4bf7a8ebdeb4e78fe'),
    ),
    ('period', 'noun'): (
        ('1997a20d72e25b250f0cb702', '21a2972e7618a9d2c8c99b19', '828d5821bcadf4a48f2d0bab'),
        ('1997a20d72e25b250f0cb702', 'a195eb0d8d00dde4a45dd90a', 'ed6957e439d58eb409b6c3a5'),
        ('37a01e911d027270ddb9cd52', '21a2972e7618a9d2c8c99b19', '828d5821bcadf4a48f2d0bab'),
        ('37a01e911d027270ddb9cd52', 'a195eb0d8d00dde4a45dd90a', 'ed6957e439d58eb409b6c3a5'),
        ('37a01e911d027270ddb9cd52', 'c0dc0d36b8999319f81047d0', None),
    ),
    ('pick', 'verb'): (
        ('341a61402856acc1c479b284', '83f03c55de666ad201f99c8a', None),
    ),
    ('pill', 'noun'): (
        ('ebc59519a1e2ed3683aa0154', '18e17003d0899a1b1e9c7310', 'c2b45f9b96dd221b63ab1b6d'),
    ),
    ('platinum', 'noun'): (
        ('36d09500f4c21bfa85ccbc99', '4d2d819bf709954cde950e61', None),
    ),
    ('plum', 'noun'): (
        ('97048c0470beb8fe2c798d4d', '568249256b617e51bd86cf2a', 'e125b6304df9eefa4b247a16'),
    ),
    ('pocket', 'noun'): (
        ('5a5b50c0e746a50b9e9a0804', '55ff653bcb85bef68d9f91f0', '1bd26ecf73017deacf72d77a'),
        ('5a5b50c0e746a50b9e9a0804', '623af13877ce61d8ba57b0cc', 'b918e0197a0faebecc8e34ec'),
    ),
    ('posthumous', 'adj'): (
        ('5a7475528ab0f672d3dc676a', 'ccc0e329f026ada20f195947', 'e78b1af4ede8146c5c722a2e'),
        ('aa184463322f12fb64526cb4', 'ccc0e329f026ada20f195947', 'e78b1af4ede8146c5c722a2e'),
        ('e78b1af4ede8146c5c722a2e', '2ddcabc55948cbe9fad75ba3', '5a7475528ab0f672d3dc676a'),
        ('e78b1af4ede8146c5c722a2e', '53128399dbb27ad5e9f0726b', 'aa184463322f12fb64526cb4'),
    ),
    ('power', 'noun'): (
        ('18acf26f0d9186541ebeee22', 'fbf94ada218a0e2b597ba5cc', '847fb5229e7b72bef1dfc026'),
    ),
    ('prevail', 'verb'): (
        ('b93b4f041a739976d381d1d7', 'c008d0d3a900cfaafa9ff189', '072c6c292be7d689b69239c9'),
    ),
    ('protocol', 'noun'): (
        ('ecce1c0275538148e7be1201', '526236b1d091213eb6c5b4ab', None),
    ),
    ('puncture', 'noun'): (
        ('2573b486fd35fb4afd1554a7', 'bc5a0c036598921c1f675157', '14d26c91906ae390110cdf40'),
    ),
    ('quack', 'verb'): (
        ('81086abd47f9b84db43322ac', '080c156f16bda6e332043a6c', 'b2d9fa1d1594e7065e4158ef'),
        ('81086abd47f9b84db43322ac', 'ef157f79b39f75b83bec2ad4', 'b2d9fa1d1594e7065e4158ef'),
    ),
    ('quantum', 'noun'): (
        ('da309f92ff944b568cfbe193', 'bd145cd4f7d0b7a7d01b059d', '89b6ade99910f5e123e9df44'),
    ),
    ('refrigerator', 'noun'): (
        ('2400c57534e2ae809c14787f', '7e626c215a92104ccb38e3cb', '775e32948810aa5cde5879b8'),
    ),
    ('reheat', 'verb'): (
        ('c1cd8e663ae99066a1da9c30', '11ee8b21a22ed63207fce768', '2d114f7749a6612b54b24af0'),
    ),
    ('relax', 'verb'): (
        ('502f82d6a52b3afddf941fe4', '719ee26cf203754d026ef9aa', '213f2fc3008fb738beb6ddd4'),
    ),
    ('release', 'noun'): (
        ('64c940774c8b40bc60195bca', 'b8ef446efbb4b1b3e4d9e001', 'b167371dbc683835109d87a4'),
        ('7f20b23df4f05e13dabb46da', '4730f74702c94d72128b7438', '7929ce395cf86d5c5814fd9d'),
    ),
    ('reload', 'verb'): (
        ('15d665e0278110d385fd22f6', '16d3e5f5c534428efb63d2da', '99b4ab5c7db48e3c0ae1c424'),
    ),
    ('replicate', 'verb'): (
        ('4e946d5745063d52b5da29ac', '7f9a7f88364783b40c1b3af5', '6000235015a314e1a9847b18'),
    ),
    ('retract', 'verb'): (
        ('8b468501958e459dfe114573', 'b9c96836d6977c8a18b385b9', 'ecdf0243d9dce01106f81bfd'),
    ),
    ('return', 'verb'): (
        ('8afc6abcbe4793c36f9354eb', '13e0ecae234b6297585b4e60', '933b1bb8b63add4b2273e3cf'),
        ('8afc6abcbe4793c36f9354eb', 'ad55563188c6a8fb2fe00de1', 'd971f6f97230f4096d5d61d9'),
        ('8afc6abcbe4793c36f9354eb', 'df90f75cf053aad272422645', 'd971f6f97230f4096d5d61d9'),
    ),
    ('review', 'verb'): (
        ('324776bea96b116a8e88b72b', '90f0fc3921c4970c55d7c539', 'f15a683f8cdb8f44d6fa4dee'),
    ),
    ('roll', 'verb'): (
        ('28a033473118da120fd792a5', '605f38c9e0851948c27a0446', None),
    ),
    ('sail', 'verb'): (
        ('9261e36d17ebd9d62944e34c', 'db1110924e1589098f0c4adf', '216f1799f96c37a698e7723e'),
    ),
    ('scrape', 'verb'): (
        ('e1112b7459b258d880c23c14', '72c7669b9829a71962492ffc', 'a42ebaf6cdd811ffbc4ef240'),
    ),
    ('screen', 'noun'): (
        ('d658689776a388b8d99c6557', '40c630f0a7cb0f81830e9d3a', 'd791af44c000e86cfcd1a86f'),
    ),
    ('secondary', 'adj'): (
        ('6d3760f8d7e7813186cf70f7', '87a23679087207c9771389c8', 'c78bac0680eea8d53b744ca5'),
    ),
    ('segue', 'verb'): (
        ('afcdb002c39dc402ac260977', 'dbd0722095d9a8a3deaa6a29', '7cfc17e824077d79083584e9'),
    ),
    ('service', 'noun'): (
        ('2978cfa4b909e72180c49397', '8e73eb784efdfd242c0a1804', None),
    ),
    ('set', 'noun'): (
        ('2f3d13d50b98a6e95a560a1e', '90165d36195712831141570e', '47994f62f532c3bc8666a1ce'),
        ('2f3d13d50b98a6e95a560a1e', 'a8cd80d216cac258caa05fb2', '47994f62f532c3bc8666a1ce'),
    ),
    ('sex', 'noun'): (
        ('d386c41b2763ca403da8a790', 'd0bb4c083b20cad3dc60a50b', '53f434bc57179cb20d78355c'),
    ),
    ('shampoo', 'noun'): (
        ('851758e57d909458b089310e', '80d175c485c3b31c852aa186', '82c2071f3ed9ad33e358830d'),
    ),
    ('shitty', 'adj'): (
        ('c057dca0597d9cf490f15154', '685b3eb9fa4dff5b49312cad', None),
    ),
    ('shoulder', 'verb'): (
        ('e2939edf63dd10e5582a58a9', '838af4f956934592c88a6755', 'f46ef92623360f01af86a7f6'),
    ),
    ('simmer', 'verb'): (
        ('0d135a2e0ede162294c0a337', 'acddb8ed026679e301083081', 'fa87ad4dce099660c71a1b37'),
    ),
    ('skim', 'verb'): (
        ('f9e8bd2aff8225e523eb3f24', '8d88b615194ff1c4717fa172', '11fbac665ed3b4e8417b6ac6'),
    ),
    ('slogan', 'noun'): (
        ('f7632b521096292bc08b0198', '7a5abd93c5c4817286749448', 'bad6e2dae9b947b43ea184ca'),
    ),
    ('slump', 'verb'): (
        ('235e54729090cfea2f61a078', 'd27b6008d49f379b74d143ee', '051b35241d6cc991587a021b'),
    ),
    ('slurp', 'verb'): (
        ('126be2a3663cda0a97d8c940', '9e3633203c4d0d88175390c1', '9c5440b3d591678d4e5e56f1'),
    ),
    ('soften', 'verb'): (
        ('9490d6f67c0e4f5e07eb7672', 'd62acb0bb7fed23c2ccc4de3', '66ce30f4399fa98afbcd00b0'),
    ),
    ('soil', 'verb'): (
        ('6dca951fac5e4fe328e22733', '626e2ce7d0f76270782b42a7', None),
    ),
    ('solve', 'verb'): (
        ('06b80d3e024f81911980d5e8', 'b0dd8baadeb68baebac2f7f7', '9841483eac95f58b506d1656'),
    ),
    ('span', 'verb'): (
        ('bf363f1933332164d2093a7c', 'aa2d7b2665f48d645c4219cd', None),
    ),
    ('spelling', 'noun'): (
        ('d671d698da2a1cd1c1b62ae3', 'c16c1187e780399d639c2590', '341bb915314953ca2b635444'),
    ),
    ('spread', 'verb'): (
        ('fcc63bc586d5a930f03e48e4', '7adb43b79f7db36371ffac92', 'e053c5b08a8827644db112e2'),
        ('fcc63bc586d5a930f03e48e4', '7b2d6e7fbe808b1c5c71339c', '04dfbe3cd110957d4eaa743a'),
        ('fcc63bc586d5a930f03e48e4', 'cd513d170bd51d00d8e3a0b5', 'ea16e9c182287c9d9683490f'),
    ),
    ('stamp', 'noun'): (
        ('4ad55b1bd2a51a754c695197', '42ff6804e27b9df0d4fb53ef', 'bb95b94fd3299313a1a957fe'),
    ),
    ('stick', 'noun'): (
        ('642f5ec7d47cc2c1e962f9dd', '9737dc7f33757e016926346b', 'fd77db9afee212a046ab745f'),
    ),
    ('storage', 'noun'): (
        ('27d75cfbf7babb05cf74c5dc', '870f4cef81536f2be58af794', None),
    ),
    ('stormy', 'adj'): (
        ('7026fdae5ae8d8b943e009cd', '1d7465e11fa59e0288cc9377', '27fc47df1974f957e3f101ba'),
    ),
    ('stretch', 'noun'): (
        ('4bbae10b8de3a829345f3c8d', '2c71184b0682ab6f848cec02', 'f3ae48b21765351ab3bb22cf'),
    ),
    ('string', 'noun'): (
        ('cbf793bb8b8188e032abeac7', '18598f66c61a48dc3669485f', '9021826096c23a1904c1f3e9'),
    ),
    ('stronghold', 'noun'): (
        ('f0d20f157a49357ab79145a9', '7da3b05982652f19c3080115', '2c72a0e9a6be919140c5e1b4'),
    ),
    ('stub', 'noun'): (
        ('949a1ca82b609822da5ce3ab', '2d4c1d8defca34c2abf5f105', 'c6e2365aaccc940ca5e13076'),
        ('949a1ca82b609822da5ce3ab', 'a286df0a516c8e10e7978ba1', '6a2fe1253c59eb20e9312a4f'),
        ('949a1ca82b609822da5ce3ab', 'd066cd199f2a2fc600bb94e4', '6a2fe1253c59eb20e9312a4f'),
    ),
    ('student', 'noun'): (
        ('113ecef7009ac2806d640d7a', '263b97bd8eae607f2b864c8b', '1456e6c634be8afae726b66e'),
        ('113ecef7009ac2806d640d7a', '431a905cb68773f2c8768bae', '1456e6c634be8afae726b66e'),
        ('113ecef7009ac2806d640d7a', '66508af843dd38e31ad7a691', '1456e6c634be8afae726b66e'),
        ('113ecef7009ac2806d640d7a', '6a87c23c3ebab87cad40c236', '1456e6c634be8afae726b66e'),
        ('113ecef7009ac2806d640d7a', 'bc44d5978673795895c4bc3f', '1456e6c634be8afae726b66e'),
        ('113ecef7009ac2806d640d7a', 'ed0cd1e1ac7fd51ca00ccc31', '1456e6c634be8afae726b66e'),
    ),
    ('style', 'noun'): (
        ('f4fa4c27c4c106900e802485', '4152dd35a636aac5fb9e3706', None),
    ),
    ('subset', 'noun'): (
        ('4c6f8081439f3b76b916a0d8', '76592de1c638a8eb6e337984', '536f5eede839aface2ce2619'),
    ),
    ('substance', 'noun'): (
        ('0f63eea08edb1eb074ea48a0', 'f851a7abc98054be8279964a', '08e7ee4bf554773262e0f901'),
    ),
    ('surface', 'verb'): (
        ('3c5f42167f19130d56d96ba4', '8d51036b0f48a0956a8eb166', '435bf75123b57af38b97fe33'),
    ),
    ('symbol', 'noun'): (
        ('5ec607fed960c042aeaea08d', 'edb4d7c16622f35ea57d7f9a', '48af21dca9a19f42dd6b26f2'),
    ),
    ('template', 'noun'): (
        ('dc9f01697d976748a00ba836', '49f599672b23d9791ed40e4f', '9a75992e625f3f9d35bc0b11'),
    ),
    ('term', 'noun'): (
        ('e750c3a84d3e72d1b888049b', 'fe824081b14a9cf869b0410e', '6a652125954d784fd495ebb8'),
    ),
    ('terminus', 'noun'): (
        ('0b2b125252ea84a7a3e95803', '7200302ca1c68439dbf7e331', '4367f3823e81dea54840afec'),
    ),
    ('territory', 'noun'): (
        ('71f29b892c3809c7ea2c63c0', '476b8e70d8044336661d87f3', None),
    ),
    ('theme', 'noun'): (
        ('fb2d05afa53d823e740899b2', 'd4e05d53b870da730983395f', 'c9974efbd597f1574fdb3e78'),
        ('fb2d05afa53d823e740899b2', 'f6aa5223d25f95a5b2b95073', 'c9974efbd597f1574fdb3e78'),
    ),
    ('thicken', 'verb'): (
        ('574ff9f2beb983a927576e24', '0f534df537b8a60170a570bb', 'a6dfa7efa3b850a26d53c2f9'),
    ),
    ('tighten', 'verb'): (
        ('9b670f89f13547c459b76a96', '1d0511d5848e2b1cb773f83e', '1e7e6d46a745fdb703f5eda1'),
    ),
    ('timeless', 'adj'): (
        ('ed320c4a1c112a9459f52c89', '97dc96e789a77e8279704e02', '6a0d581633421a0ca1d344c2'),
    ),
    ('title', 'noun'): (
        ('dceb3f14d438a83070b15eee', '4c6ce5e62355f1636860e459', '19d870a53e24b1e924590dbd'),
        ('dceb3f14d438a83070b15eee', '5975d816b89737306d9cea4c', None),
    ),
    ('trace', 'verb'): (
        ('1f50ce4e616547e8f1b4b4f6', 'ea02858489183daef3521965', '61d10d6877c347c3a760d0da'),
    ),
    ('trail', 'verb'): (
        ('beb84b5ee216ea9fc301efe0', '197d8a0d24d66929bebd5216', None),
    ),
    ('transfer', 'verb'): (
        ('a3eb28c1018ff7ddd9e92193', '41ed9589e060cdc78cba726c', '18aba24f006b0de857e517b7'),
    ),
    ('transit', 'verb'): (
        ('bde19234323eee77a53fdf44', 'f8f67bd639223167fffc3327', None),
    ),
    ('transmission', 'noun'): (
        ('cf9d473b0647d1d4f14d4065', '81402470b56d34a4dab8d859', '086113e600cb2a4ee3d2d72b'),
        ('cf9d473b0647d1d4f14d4065', 'a42adb1043e922b50d45f14b', None),
    ),
    ('trio', 'noun'): (
        ('455562fe236ff0795674b740', 'c40822a37ef9fa64e2d99755', 'c12a0d0013f0e3d9de804b52'),
    ),
    ('triplet', 'noun'): (
        ('32ad8d2fbf91e6c3d8dd9d48', '6a66098ef50b619826793b52', 'd477edd5cd7a87edef03aafc'),
        ('32ad8d2fbf91e6c3d8dd9d48', 'be8c77942b5a40e8b37418e1', 'ff55a0522c83a46b1d2a1a1e'),
    ),
    ('triumph', 'verb'): (
        ('81323e36ae4154bf022f9e8a', '6d33ce5d0e5be2fdef994a13', 'cd9e9ec4f3b9f7d03b68ec26'),
    ),
    ('turkey', 'noun'): (
        ('eacf146f55e9e4e650b95435', '44026d00f9ab4a6b386e70f4', '8cae4e0a3cb05ba926874fb7'),
    ),
    ('uneasy', 'adj'): (
        ('27db076642807f5808ab37a3', '5acc0a0612624d0c1573931e', 'cd4f54552ad656163d613a51'),
    ),
    ('uneven', 'adj'): (
        ('6d04d95913b2bf49ad15c5b4', '2bee144b3d8b52895d20eacd', '17d304b863a7d5b7f5180d43'),
    ),
    ('unveil', 'verb'): (
        ('319c910fdbf1445beaeb63c0', 'a5bce06bf21d9c30d2713f8e', 'b8626819a7c4e4e6ad846acc'),
    ),
    ('vacate', 'verb'): (
        ('4ce76703d427f1a9c10e723a', '0d67a967a3becccf97df92be', '885113548e23fb931c5bdce0'),
    ),
    ('value', 'noun'): (
        ('886fdc242d2a7adb117c167d', 'e8ec32eaaf3ecc37d7516fbf', 'a3702298fbb427dfff448eb5'),
    ),
    ('vegetarian', 'noun'): (
        ('d663aff088dda72ed70f4e6b', '6105bd6bdf49b580ea2ba9d5', 'b276fb2ff3418997fcb6dce7'),
    ),
    ('victorian', 'adj'): (
        ('936e8f62c15220918900b41e', 'b2d9f2e0742d234a477db7c8', None),
    ),
    ('viola', 'noun'): (
        ('035f1d1ac4d09c8774877b44', 'b9f8577bd59aea40ac8a2e98', 'a847c625888756ce79718b33'),
    ),
    ('volunteer', 'verb'): (
        ('dfb2e5e258baf8712bc501a4', '4d5f327729d0fee4e4bda4e5', '1bb98d21340ad8706fb74c69'),
    ),
    ('vulnerable', 'adj'): (
        ('6dea688a82a04c34b458c75c', '9c650505940f041e1ba3e53d', 'fc5bce27dc1e86da04d81471'),
    ),
    ('waist', 'noun'): (
        ('8e99007d2eeb0f412fe5663f', '07fe0bdd08f8ec4dd4a111e1', '4d9672dcc8595ba1e9ccee02'),
        ('8e99007d2eeb0f412fe5663f', 'ad3572f68a0c279240b0c7ff', '4d9672dcc8595ba1e9ccee02'),
    ),
    ('waiver', 'noun'): (
        ('b7a884693222f9d9ce658c08', '27007a302311491ef63c48ac', '461b591acb9156b1478fa34e'),
    ),
    ('wake', 'verb'): (
        ('21159a7ddade1b1e960ed248', 'ffa0ee50dfa04353c8590116', '31072d91bb492b17427ce163'),
    ),
    ('way', 'noun'): (
        ('42e7309cf7cde04cb909a66a', 'c5925d24885149828946d9f6', '7defa955ff039cb9b8ee9737'),
    ),
    ('wildfire', 'noun'): (
        ('11fd8eeb1a86c045511a34f2', '1cf3b6a519586cfb7e393334', 'edb27eac0cb71046de7434bc'),
    ),
    ('wing', 'noun'): (
        ('cdddeff03876c7a95a955ddb', '09fc8a2fff2850d07b666812', 'e497f1e550d27035ad707211'),
    ),
    ('would', 'verb'): (
        ('cdfb0980075e959cc4375a12', '6d2fc12be3c3018215e0c38f', '79794de1037eacc2c0a1f5b8'),
    ),
    ('yoke', 'noun'): (
        ('21cd749ac3dd4f98e010f35e', '6019ba5881a1e98445ac0191', '84bb5c1ee17d86734a1bc883'),
    ),
    ('zip', 'verb'): (
        ('a44588418c5595c2464d94fd', '6d898fb9b1493dcdea4a030d', '4d776b00c6bdffb2028c5be0'),
    ),
}

UNLINKED_GLOSSES = {
    ('052861947edff2c9a0ded8ec', '077eabfffa42c8f76e6f4e15'),
    ('098a65067b4350e3691c938e', '342149a6c1f982d0e9420e9b'),
    ('0b9f4a7f4bf11d20e7e9b0d3', 'af4b19fc870d09c2cb8fb78b'),
    ('0f63eea08edb1eb074ea48a0', 'fb4e076ae7bc85e229543926'),
    ('11fd8eeb1a86c045511a34f2', 'b891ec7ac98dc01d9ef0edee'),
    ('18acf26f0d9186541ebeee22', '765ded99fa8583e5d0781157'),
    ('1932aa9c070ba7688f71381c', 'ad88deec2f25f34251c3f033'),
    ('1bad050e9d447519172330a1', '954d8bf4e3d8b357d37b1cfa'),
    ('1f50ce4e616547e8f1b4b4f6', '016230526bc3cb29dbc69fe6'),
    ('2907bbc78dc72ecd9e7ebf72', '21c3bb1466e0fb5eec80bebe'),
    ('2b307fc069e6449f27a0a358', '485a0add93a97873d9dc89e9'),
    ('2c8191387c9ad7dfa7216887', 'cac2fa6c8a6c797b98daefdd'),
    ('2ceee9b7f149f26a66cadc13', '867aec0ea9b414e08e2a157e'),
    ('2f3d13d50b98a6e95a560a1e', '2013f71330e63e1da62afd53'),
    ('356a2dae7d85d1a2a603f2c2', 'd2fc8273616b00b172242584'),
    ('3688e1dd9264c501dab7f015', '7b6f84b1ab858be9c995e373'),
    ('36d09500f4c21bfa85ccbc99', '22a8e82cf72ba916013f4fd0'),
    ('3964eea9a18ca93395725f74', '5ea26450e1771661e9185d2f'),
    ('3bca7c3c078eede05162866d', 'fbe05f358a2b8fd74a1498c2'),
    ('4b37bc420776d1f5ac1b384f', '5091b85893805018d4f660f3'),
    ('54895f1658c87ae7f6d890ec', 'c9b5cc90e3ac3b0502b901a3'),
    ('597a7d1fc1debdb3d91bf766', 'c436ad69685e25158b27d960'),
    ('5a575cb0e544a316550c7893', '0325e604d5f7b1969e752527'),
    ('5a5b50c0e746a50b9e9a0804', 'ec9d8e15ea4bc29d7b99604c'),
    ('617dac4e7d8c394462a382a5', '4864b0cb2ced93193cb2848f'),
    ('62d1133f4113c54cfc29f055', '99d24ed63735d3e19bd4e656'),
    ('64e8b2b8ee0102486f353528', '80ccc510c2fb680b00b569bc'),
    ('7026fdae5ae8d8b943e009cd', '586cdc646227e2b161d015bb'),
    ('739a6b6edf80be6abd33228a', '54360ce7e13dcc03de367322'),
    ('808a1046a4fa250f5984722f', 'c340de406a7c26c7b92d5900'),
    ('80fd51a7dde45e9ba7c2dbb0', '6e2aee96ddadb0713273db42'),
    ('83b57993a382f482dca34351', '93ebc8640f67dc75fadbf753'),
    ('884eebe68074d3b28c6adb48', '5cab9c4ab2a7f2fb83bad25a'),
    ('8afc6abcbe4793c36f9354eb', '39732d0997b2f7e1b2c91439'),
    ('8b26a62642c6c136f7d1c0e7', 'bcc7fda1f9039c29976470a0'),
    ('8e99007d2eeb0f412fe5663f', '37f83bb77ee92bb562e980b2'),
    ('9c6e44a132e88c3e546f9f1f', 'ccaead1ea6fbb8297ff5c099'),
    ('a6b62baa394d239d077c3f85', '86b699446fe52108890beead'),
    ('aba77dac4b6b02bd1a965e74', '1ed4de9327a770dd0e5e4d18'),
    ('bae2cfc67d74088d03b0b5ec', 'b6888bc5f28c2b1e19f3e609'),
    ('beb84b5ee216ea9fc301efe0', '2f6623c975e40be886520ccc'),
    ('c0ab2604b320144cd0085d72', 'd56bd055684557fd6ab5ed14'),
    ('c4fec442e238d6aaeab16071', 'b99c84aadb964cc7b4600d7d'),
    ('c95a0821981a3ba88c13a7a9', '59e8f1b944d0047fca0418f5'),
    ('cba296834ad6416460422663', 'ae6941fbde9c40165abc5ac9'),
    ('cbd1f88b883706cc7e751865', 'c1811edb192e38522e40b48c'),
    ('cc3cb9c5abf19e3f14e1f050', 'ce638b2d6b4f9d75cbfe5371'),
    ('cdddeff03876c7a95a955ddb', '648ea861da1d1db0dfaf0242'),
    ('cde44882d38de511a35687f6', '869ab9079cd39aef807d77a5'),
    ('cdfb0980075e959cc4375a12', '0521b4f63639fa8db8891ace'),
    ('d386c41b2763ca403da8a790', '40729d4e7dfa6323801b79ce'),
    ('d658689776a388b8d99c6557', '1bd4ec366695b5cf9bf8caaf'),
    ('d663aff088dda72ed70f4e6b', '8c16d1b8722c761de9ccc8ea'),
    ('d820e6d9a29d15f76a201ab8', 'd1f1d70db0b16bd9538ebdcd'),
    ('dceb3f14d438a83070b15eee', '86828ae5824f767a3a2d15c7'),
    ('e08e560d18c33c9507029505', '933a1cf8d7282bdc8503b235'),
    ('e5f44528d4408c67fb4a6cd8', 'c61ccc63e10f09263c61d83d'),
    ('eacf146f55e9e4e650b95435', 'f2ac601bdc70706dc054e7b3'),
    ('ebc59519a1e2ed3683aa0154', '719b7809cbdef042447ad3da'),
    ('f8da9e8d8aa2588ab7488547', '4ae2907623570632fe56cba0'),
    ('fb2d05afa53d823e740899b2', '1d4a67049aa226d36447b343'),
    ('fcc63bc586d5a930f03e48e4', 'd2390e70b5ec331651c3bb09'),
    ('fe3e9cb8057f5b233508becc', '4f87e05b81d3d27e598a0428'),
    ('ff32dd90b11d955ef84d31e8', '4c3945ac3c9b5fc902cce1da'),
}

WORDNET_LINKS = {
    ('acquaint', 'verb'): (
        ('7f5c7db2bd33ba5a83fe63d7', 'f2dc817c337fdbed31933184', '3fbb0c1232296c253d1b719b'),
    ),
    ('actor', 'noun'): (
        ('9dd7b2d01a45a12e7ffa3a16', '5537b796b8cfa5eec70db0b3', '0b3cc0eb7bad16f1fa50350a'),
    ),
    ('afraid', 'adj'): (
        ('fa08343747672a4e89ccd548', '39ddd1d0262ed1c8af7ccdb1', '629e43d981f567baa788e15a'),
    ),
    ('agape', 'adj'): (
        ('d6f9905f8d6777716a75f01a', 'b93b0c60be1b35cc8a7c8d43', '30c8c3d3f6e419f3d04d0791'),
    ),
    ('age', 'noun'): (
        ('a63dd2fe64711dc95889013d', '07941087e35438bda5accb84', None),
        ('a63dd2fe64711dc95889013d', '27dc01ce102ed317a165f5d1', 'ad9e4d4d696311587dfa2b9c'),
    ),
    ('airing', 'noun'): (
        ('98ba5c247fdc9ec5c2411d48', 'a898f0b165b0ff9e9fff26d1', 'b5f416d445dd70338dca87f6'),
    ),
    ('alpha', 'adj'): (
        ('2f2aeed1605641017bd0f2da', 'b75a63198c230894e5d7d794', 'f073acfb81a98efd34a17406'),
    ),
    ('atmosphere', 'noun'): (
        ('1c721090f2c8fb4144986ebd', '3092f125c8dda99945e6af18', '4cde78e290d2067a11a66c43'),
    ),
    ('away', 'adv'): (
        ('e3d7e6eabe86a6a69bce94c3', '0efdaf899c3e00af411a5ff1', 'f59cd18a71ff7fd97ca359e5'),
    ),
    ('bank', 'noun'): (
        ('00fdb3e6fb3bc5cc74810000', 'c869f6a00399b1dbf81fa25c', '9a254a03e23461f8b740a571'),
    ),
    ('beat', 'noun'): (
        ('7004d7aea801c5328dc74947', 'ae49c729e6171c5ed7605ffe', 'ad4b5c03813e443cc32ebd1c'),
    ),
    ('bed', 'noun'): (
        ('5257bcd12b6fab4496adbce8', '62a98a5c84cc651719533820', 'b09c8edbe074e687f6f65b8d'),
    ),
    ('border', 'noun'): (
        ('e65b265974810640757c7d49', '853cc6f979176ecddfbb41bf', '34aa07e31e03f3277d45bfbc'),
    ),
    ('bottom', 'noun'): (
        ('94f26ca2c4fa32933810da17', '43c6da8bbe9f8b3f55943a27', '0d076bc20654155c75f14150'),
    ),
    ('break', 'noun'): (
        ('00892380dbd45108d87cec95', 'f9b45daf4d0be2af3cfb585e', 'e275c2cef0ae022fb502f3ef'),
        ('d162db641f977304888d432e', 'f9b45daf4d0be2af3cfb585e', 'e275c2cef0ae022fb502f3ef'),
    ),
    ('break', 'verb'): (
        ('523f9a4910686e5267f53497', '8102ada2ad3740eb03fedfb4', '48b8d9495bb34983ece86f4f'),
    ),
    ('burner', 'noun'): (
        ('9714a89e6156516b43130419', '0253ea18c60f4110bc310680', 'aae6d29d8fa6772206a221c2'),
    ),
    ('business', 'noun'): (
        ('84a0c3cc7a3b2536ae1439f5', '0b731c518885e3d0e28b0b04', None),
    ),
    ('car', 'noun'): (
        ('ddbc7bb6a6d248fa95c9ceac', '16b8164b6af9e588ea736404', '874e1cdb100d51bab755eb2a'),
    ),
    ('career', 'noun'): (
        ('e5f539c072889cfbb891ac25', 'd79864bd216790446cffed13', '76ec0c6296ec52b75322ee0e'),
    ),
    ('carrier', 'noun'): (
        ('6235fb7b70c88adfc9ee63ff', 'f8d0195dbe4c5d2a864ac793', '0ef217d006d34152e2fc2cae'),
    ),
    ('center', 'noun'): (
        ('c6400fef2eadd430766be503', '23985bec5bb247cf70048e63', 'd119df596d88e8934fb3b489'),
    ),
    ('channel', 'noun'): (
        ('620d9d184d31ff0afdeab714', 'c1c239e51f7ddc4b29501875', '4e11895fcd5b7b943d65b825'),
    ),
    ('close', 'adj'): (
        ('539878a7f9e46cadb7258938', '23a725e5620d18f0da348c96', '0eee9c8798d2d58816025535'),
    ),
    ('considerable', 'adj'): (
        ('35016f102c668d6eff730f80', 'ddc1eaa5ea7f772aca18bf01', '7929f903091abbf0133ebbd4'),
    ),
    ('corpse', 'noun'): (
        ('0aab4adcbfd2b2faa1c7b7bb', '71022a1e15f3aa701b7f2037', '3287716cd2a591092b7dba85'),
    ),
    ('count', 'verb'): (
        ('df7e6474a9a222267b802dd3', 'a9dcfb4cd2bfe646e79406f6', 'ee55fbb568ee2a64f117501d'),
    ),
    ('crotch', 'noun'): (
        ('e07a69197ded704a990cca3a', '68a30e3eb3be80293691c028', 'c259b9f36df16446df71de36'),
    ),
    ('date', 'noun'): (
        ('52bbdf47ff2debeaf1bffa9e', '79e352cabfd2ef04aca046cf', '087afdfa386014ba08d4f900'),
        ('a98e1c2e8bf10dafe4ce304c', '00a865b67c4e5adcf1a4e3ea', None),
        ('a98e1c2e8bf10dafe4ce304c', '079825c0a460c6f81d347a9f', 'e7ee0383b3f3b8efc55397cd'),
        ('a98e1c2e8bf10dafe4ce304c', '5bf035e060d2977c413e9f5a', 'e7ee0383b3f3b8efc55397cd'),
        ('a98e1c2e8bf10dafe4ce304c', '9c45e2ee161610d6c59fc81c', 'f34ea9d623e3b52ee952bff0'),
    ),
    ('deal', 'verb'): (
        ('e8747ca0aec401ebcd485e13', '32be2b2b39fbdd4d039d2177', 'be3b4cec813fa1ea61f3b1f4'),
    ),
    ('deceleration', 'noun'): (
        ('a2987e1e4ba3eadb7cc36925', 'de15e6fd925c57cd8bf018b2', '0ac5189f295e15a741fc1b86'),
    ),
    ('definition', 'noun'): (
        ('e707f2c5ea4f5512a82ee129', 'b582e862e256e6e1a535a5d6', '569aeaba5206d176d9ee512b'),
    ),
    ('dew', 'noun'): (
        ('3d1acfee148dff477d44c562', '202ac5814a88cd276dd1fee7', '4047855d7286da13fd689902'),
    ),
    ('dignity', 'noun'): (
        ('c299f3dc22215ca8dd604b0f', '4077aaa8659ebb840c84d35f', None),
    ),
    ('dissent', 'noun'): (
        ('240da1855b95902ae0d805b2', 'f2a306c264b8c0ddc0140bda', 'f9f4d5f0501dcf421de2e076'),
    ),
    ('diurnal', 'adj'): (
        ('e88203b45a85142a46112cf1', 'be35b68fcef67427a163d4c3', 'e224cc2ce37629f7eb83e890'),
    ),
    ('divisible', 'adj'): (
        ('0e6287f3a9fa7e9b89a6fed7', '9d80a96e226304de4edfcc1d', 'd96e2a1b8ba280ac65ac2ce9'),
    ),
    ('drive', 'verb'): (
        ('93c1c0f4f15c7ae57bb462fc', '2e8271a5b8b3a24a88f202a2', 'd65d50606dc4af1765876963'),
    ),
    ('duffer', 'noun'): (
        ('bc794bc6d7029e1b72427043', '38c5c7c527074843f0e7439e', '23f1dc7ea228c7c24e37a912'),
    ),
    ('dust', 'noun'): (
        ('ecd1f50511165bc04e9212cc', 'af34e8485e5fe30b158f7419', '31c592830c891a1a8d675f3b'),
    ),
    ('equal', 'adj'): (
        ('6ed5477071dbdcd585488bce', '68166f88cffa40856c5362b1', 'be7cd2dbc607ad32d8ab47bc'),
    ),
    ('eurasian', 'adj'): (
        ('9ed39a313258c89c08bdc963', '10cd336e784c7b7b9fed77e0', '2c88c75830f23cf449b782ef'),
    ),
    ('exhale', 'verb'): (
        ('0559e96463e9f2b23793cd45', '023ab07f2c8e730103d934e8', '145ebf901384aed9c282be49'),
    ),
    ('eye', 'noun'): (
        ('5751a1ce2830d434acefba00', '548b16a7a851c23f8e149a42', '09d1323105cc3a450efd09a0'),
    ),
    ('fast', 'verb'): (
        ('abc41c3128ceb5def14664b0', '7a491dcc7b4bc915c828f7d1', '231df74ce0520a467713cd6f'),
    ),
    ('father', 'noun'): (
        ('908b31912e87e3ce228c6d8a', '4ef44891698d4889ae85e64d', 'df7c40e873b15142fdc0b177'),
        ('9ee88c204084b46c77373bc7', '4ef44891698d4889ae85e64d', 'df7c40e873b15142fdc0b177'),
    ),
    ('fiercely', 'adv'): (
        ('2f93f38fd230cf3dbd4b535a', '9676bcc5ea61061eeef8243e', '0aa57cf169eb3ddb4cd7c6dd'),
    ),
    ('fire', 'noun'): (
        ('8c3a4f82e6061c0febf969dc', '37ac5e785558d4b189e1fa45', None),
    ),
    ('fix', 'noun'): (
        ('6020285d2d5b571a9c64df0e', 'ec38e3b8f6cfebb7001c47f8', '577343a46ff8a0bfd4941185'),
    ),
    ('flesh', 'noun'): (
        ('175c919c344f0171db19032a', '31f2b7840b08e04466e44c89', '7a6064f139bde9b3fabbc294'),
    ),
    ('flurry', 'noun'): (
        ('19e9f22d33435cd669473639', 'cf5064f2030f8d903933a4c3', 'b364e2bea4a8705dfd570c72'),
    ),
    ('foam', 'noun'): (
        ('35cc2fe469e8d542d73e55e0', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
        ('48f6c9d4e15f28d1ab0fcf71', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
        ('708d7b73b2ef71bc3ec8fd2e', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
        ('7256b5474c80f98b3a1d5ed7', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
        ('e1a588cce7e5ab71e7ccdf99', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
        ('efb15a2cb9c733cee1266b92', 'e6a047dbb9c6fbc8787ee14b', 'c656690c86e7947643f08e5f'),
    ),
    ('giddy', 'adj'): (
        ('07c0d6df4afee6849b34d4ac', '56219485d2d2335a7b5242c7', None),
    ),
    ('give', 'verb'): (
        ('d74c8b1cb9a16b8d2c032372', 'f3f2f879d33acc53e6fee9b6', '52f7b49c7248b7da9bab8c82'),
    ),
    ('go', 'verb'): (
        ('f8940549d3ad495b65b12eb7', '02d5eea0d88326f501b68104', '2f285f681c3bcee7d787bba4'),
    ),
    ('grace', 'noun'): (
        ('0331ea32575fab3275b2bbb6', '4e1e2e5ad3924a7f72164f6e', 'ddd865b18684d3305e44aa4e'),
    ),
    ('guttural', 'adj'): (
        ('b760bee6177180c0a72f5b26', 'eb25e322ac424ca5fac4a4e5', 'c3959b4b890c58e0ad0c20b3'),
    ),
    ('hairy', 'adj'): (
        ('7973e830ca3a7bedf036fc2d', '9e2c38bee3b466e0178b874c', '52bc210737c6a0fd69e601b4'),
        ('b0009cccc5e0e5449a7b5f48', '9e2c38bee3b466e0178b874c', '52bc210737c6a0fd69e601b4'),
    ),
    ('hard', 'adj'): (
        ('f8e89fb0fefe9e50bfad7249', '5b20744244ac9328033f1f10', '96820b89e15e3af328971288'),
    ),
    ('inside', 'adv'): (
        ('6df84f7f337026ea56b9a48d', 'ff8420ff2c0d70628a82acb1', '1116e4665ccb4f2acc06102c'),
    ),
    ('institution', 'noun'): (
        ('5367ff91d2548e601e597f0c', '89e61734a1beb3e0a2d3d3b9', '7ee51721976cd0ef0ea16bd7'),
    ),
    ('intelligent', 'adj'): (
        ('0009bd331bf7d5d9cf9580cd', '00bede69f7fa22298f3e80f9', '23383a56159500ef1a81f17e'),
    ),
    ('invertebrate', 'adj'): (
        ('33ee004dcfa987edfdf2b0db', '44264c23d5f4036ee6d90257', '07ab22ea7bd77c2b068c1a6d'),
    ),
    ('ironing', 'noun'): (
        ('76d6421528e08e6262f628ff', '4be4b55361d8cbaef6a6d6e0', 'ff9937e8160d167650379d84'),
    ),
    ('jump', 'verb'): (
        ('d34f7788d821b4fc20394614', '1c8fe29baf1ae002a2495214', '2ae99033daa587f8a9667f67'),
    ),
    ('juxtaposition', 'noun'): (
        ('83e31d97b5bd249812d7b76b', 'bae319828c978ec485d7d3e8', 'b87c1cd231c668bd59ab8dfe'),
    ),
    ('life', 'noun'): (
        ('f2232a72a1e1eb2a09e2bc34', '5318979f011cbaef06ec7456', 'e489ff2253be936c2341945a'),
    ),
    ('line', 'noun'): (
        ('bae2cfc67d74088d03b0b5ec', '3c16afcaa70880d895eaa9be', 'e0bf8cac31bfa3206f68b718'),
    ),
    ('love', 'noun'): (
        ('314e0e08031eba097a5fbdaf', '551768503f97dad2a669e2f7', '439c1fa43a7271e8baf0c2b6'),
    ),
    ('major', 'noun'): (
        ('25512e83463156b8e69081d0', 'b17819f5685ae2a2f1647c20', '855f04bb96b75625251f6977'),
    ),
    ('make', 'verb'): (
        ('f20cf964c49100d1cd4acbc4', '9475af4597e4df7be162b724', '3dfdf75ccb4621f30980a83d'),
    ),
    ('mannequin', 'noun'): (
        ('155f14d1df1674aab0cc33a2', '95da088c0558e8a166630e89', None),
        ('952290c68abec0d23dac2d05', '95da088c0558e8a166630e89', None),
    ),
    ('mean', 'verb'): (
        ('598bf9d64aeaa830080d3589', '566e9f6f476a26e55fcfd345', 'c015d7489f67a57d58b1111f'),
    ),
    ('moment', 'noun'): (
        ('d33ae31fc67a25c8ea174321', 'b8b8f7db84fc41b3794e686c', '061410df8f2675ff5fa6f5d6'),
    ),
    ('motor', 'noun'): (
        ('d6bdd02be54c393fd01500d6', 'c59f71db2c3bb65bde20730c', 'c180b24ad56e0e5621fe7197'),
    ),
    ('occupancy', 'noun'): (
        ('9027b8e35142d4d048596ba9', '028ae4e04810d457df159b1e', '22e94ab37e9211faaeae0afb'),
    ),
    ('old', 'adj'): (
        ('24d705ddd126a65d1a7448d9', '4d31355323192eec9fa7a78a', 'f07d15fc1244c37f838c0389'),
    ),
    ('opener', 'noun'): (
        ('b90195e11cf926e04a64e4e1', '9137d8c9d21ed95704bd7287', '6b4b764908242ca26ef687d9'),
    ),
    ('operator', 'noun'): (
        ('552d137c0a17b5273a8fe7c1', '2e0a1171363a4b35c3aad965', 'cbcd11cd704ff69e9fdc8fe4'),
    ),
    ('orient', 'verb'): (
        ('2cc13d762a2d2767226b42df', '428bd7c6493143cab4643aea', '6b0f456815ac362e365e78f7'),
        ('71c232f6edd4113479cff3c0', '428bd7c6493143cab4643aea', '6b0f456815ac362e365e78f7'),
    ),
    ('painting', 'noun'): (
        ('74269d00a41bfe82350c2215', 'a8db528137c49104762ac2e9', '0d01ed0ac1aa640b3017e347'),
    ),
    ('persian', 'noun'): (
        ('cdc81e7f3ff2265f6dbc6978', 'c0708ab20a4bc3831cf6cbbd', None),
    ),
    ('perspiration', 'noun'): (
        ('d92d58acb45411f7aa9a73fe', 'dc1f552a8db7000d79b2b1cb', '4ef2cdcb8e2828f055450f5a'),
    ),
    ('picayune', 'adj'): (
        ('96de2013dc829831e57a8009', 'b3e6fc8a9408d539f7cda014', None),
    ),
    ('piece', 'noun'): (
        ('121dface1dd3537ccf8848ff', 'de5d9a3535f1d91077092d0a', 'a642f10ab65c02af34f4be75'),
    ),
    ('place', 'noun'): (
        ('abac050dd29fb7563b8f3854', '1a47c870044f4832c9149ab2', None),
    ),
    ('placental', 'adj'): (
        ('23e1ea5e5f3fea63a9d4ab2a', '5d041bf84365b3a1d2fa8573', 'c686cbe3cf88be7bd84a7f30'),
    ),
    ('play', 'noun'): (
        ('a0ae790e0e31c70077114775', 'ed27f0d72a3f66d14710df08', 'f1368382d21d473175ecfa37'),
    ),
    ('polar', 'adj'): (
        ('d55a2762fe18d66bb682246b', 'b987ee2db9828258c50ef11b', 'ec28972ba7e7bda0974fca0a'),
    ),
    ('policy', 'noun'): (
        ('d0f90136f08d0688fd0493b1', '0cf34715cfcd6e5b9b519e80', '9937c187735c2482b11c07a2'),
    ),
    ('post', 'noun'): (
        ('00db8370e13f7b7847ac4380', '75dce9a353f71e3ddb54db7e', None),
        ('00db8370e13f7b7847ac4380', 'df1099382d16aa580ef60f14', None),
    ),
    ('probable', 'adj'): (
        ('b24e06c4526555de429f11f8', '60e378feab035b96748cb34e', 'a902fc99d6bdc2f85e8e2352'),
    ),
    ('profundity', 'noun'): (
        ('17a0f9d5342b1069785bd311', 'c6887924250d711e11a84995', 'db6efad2f536dbfaafed9d6f'),
    ),
    ('public', 'adj'): (
        ('515e076d73bffda3d148fb38', '85cb675ceed8bd2e878ef70f', '84e45a76de7bdba7ed4136f2'),
    ),
    ('purchase', 'noun'): (
        ('d8f4502fa0b99ae7a7a4b805', 'bc31b2bb20c64297909dd5bd', None),
    ),
    ('reading', 'noun'): (
        ('a9d8cfc24b991dc37441bec7', '2dbeb08596f9987bb0ccb6b8', '356bf4217c78a0c65bededbb'),
    ),
    ('ready', 'adj'): (
        ('6f26b7e49211f78deb54ff59', '5e837b40441713c4cdf7d371', 'b8a5c7921c78139c1116d9b7'),
    ),
    ('recast', 'verb'): (
        ('6efcc31765f380d30122e0b1', 'bb6cf1bb2cbcf35b8037e14d', '87dc59563764817fc7c53c22'),
    ),
    ('reconfirm', 'verb'): (
        ('6720fb42f4f3a3ddb79a00b4', 'eab4d614163dae3b958822cb', '811c102c6ab8a06714823aab'),
    ),
    ('reductive', 'adj'): (
        ('35c817473cfe9eecc51a9c1b', 'be172360b3d9710e718d0d7d', '49fc42a64b632a55a90b8150'),
    ),
    ('reflexively', 'adv'): (
        ('02a3aae4c0a13e6d90be048a', '64ba2965e74ba30667b24530', 'a6433f3bf1d729989e27df8a'),
    ),
    ('remote', 'noun'): (
        ('5c1890815f171c6aaf41a1c1', '953b8572b662969ea079c9bb', '431229dce4f8c26045017a50'),
    ),
    ('resettle', 'verb'): (
        ('c723cb19d3d710d075180482', 'a148a2844118a0715848c4c6', None),
    ),
    ('right', 'adj'): (
        ('eed4cd86e27de3e4865008a2', '209ec044c37470840a653078', '6b36e655d9ba3a41eb9e0d0f'),
    ),
    ('right', 'adv'): (
        ('2bd4c91e92ed53d32fbfbf5a', '719ad76ff1c0f932ca9c8516', '920d1e9809a133d7295f2266'),
        ('2bd4c91e92ed53d32fbfbf5a', 'ada8effb06001f3e62414067', '52f18aade1b67cee6a357379'),
    ),
    ('rock', 'noun'): (
        ('df7143e7abec3b2cf816b275', '5262b1d0b1b55292e63da4f4', '5cf8fc77a43d6f21885329aa'),
    ),
    ('roof', 'noun'): (
        ('865c33f460caee447a3fd539', '642817b1ac495040ac471b3d', None),
    ),
    ('sanitize', 'verb'): (
        ('b40a22d44d2ed5855ea7dbd2', '02bfd23c774332c6a3efc212', '6c3bc72df44cfde4baddd398'),
    ),
    ('save', 'verb'): (
        ('48c765dbacb270c3891db49c', '2b7969bf384da5471715499f', '8fd2a91cc55775aaa04f8768'),
        ('48c765dbacb270c3891db49c', 'fd370fdbf55be015be9819f1', '010133a63a13ac71f0069b47'),
    ),
    ('scaffold', 'verb'): (
        ('827f674a99391ddd32335052', '70ef4ce3485ef3f46991eaa1', 'de1412890b46f4393c15c5a4'),
    ),
    ('scalar', 'adj'): (
        ('c4c1040c77c8f9b5b69a43bc', '31b04a5e234f5ba3ca6ce895', '48c81d1ad3e08839968bbd77'),
    ),
    ('score', 'noun'): (
        ('22fc0d57aff29e55c7dd01e1', '1ab804b5ac967b68c5183823', '1f868895cdf201a11c3a6ca9'),
    ),
    ('seared', 'adj'): (
        ('9fbe156bbfa8f661ab2a3723', '1987b80b64ef65cb57762d3c', 'a3930a336b7168a0d09ac384'),
    ),
    ('shower', 'noun'): (
        ('8c84f8dd109a9247411aea6b', 'ea8bff10203f804cc8bb83df', '63af506b9e012588e8cc5318'),
        ('913fcbca4b88b5259656eebe', 'cdedef0edf488bd4457b9ed8', 'b0bf7b216fcd104b22effdd4'),
    ),
    ('side', 'noun'): (
        ('427cdf48e2625cd241b5432e', 'b2b35176a736a73feef4a294', '6afe4f7e62bbbbd3b3d8ecd1'),
    ),
    ('simple', 'adj'): (
        ('c91927af2cf887bb1d70c53f', '2920836214cab289288bc954', 'da23a61636e6a3f9a72bbeb0'),
    ),
    ('soften', 'verb'): (
        ('66ce30f4399fa98afbcd00b0', '8d9ac0a9a3b4f16e8596361e', None),
    ),
    ('soil', 'verb'): (
        ('3d0fae9262a61a92b3166125', '5908abe726f6fe19d78d5d8b', None),
    ),
    ('song', 'noun'): (
        ('af9386c833342ffd64dc5eac', '024b176cdfb9e00be3773d81', None),
    ),
    ('southpaw', 'noun'): (
        ('2d84bc451f5f8531e4c277f0', 'a19c6e35d008d5a5d86de143', 'a7de1b9ee8c8b3fb9d7af7f1'),
        ('c3400e7b466a942ef1db7dac', 'a19c6e35d008d5a5d86de143', 'a7de1b9ee8c8b3fb9d7af7f1'),
    ),
    ('spatial', 'adj'): (
        ('28cff38a37f713ab39ee49ee', 'ea06d884d51f4cf187f333d6', '585d62f2f5d40fb04be405a8'),
    ),
    ('splinter', 'noun'): (
        ('82e51877235a0f2e5f46a305', 'd6affafe3bc4d83ccd7b9589', 'a239fc307eeda4b3e66cfaf9'),
    ),
    ('stage', 'noun'): (
        ('894878e92cf72e60b3bc2f7a', 'b3f74a4c6a4f67ab3607506e', None),
    ),
    ('stagnation', 'noun'): (
        ('02122c243c7e2490d1be441b', 'b630b3cf64f60cb121be6daf', 'd9d063791d92255f7f1e53a2'),
        ('eb46e680bb9e6566a9917fb4', 'b630b3cf64f60cb121be6daf', 'd9d063791d92255f7f1e53a2'),
    ),
    ('stampede', 'noun'): (
        ('d95e09cf73b34408c73c9e85', 'e390839ee7dc51021ad3b62c', '8aa0117c13eb7a46307c6387'),
    ),
    ('start', 'noun'): (
        ('b65a9c4df2ce5fe1b3fda524', '7ba48359b6b326b984a5afa9', 'bdca60036c18050ca7f494d3'),
    ),
    ('stone', 'noun'): (
        ('24666c9449c8ec2ad259beb5', '0fb334576b0a9a631d587874', 'bb686bee674c18683f012aed'),
    ),
    ('stuff', 'noun'): (
        ('c45484f2314012c7e7266617', 'f1e8a03867fe8e51d3864c69', '5f0c6965a27acd1745af1a4e'),
    ),
    ('suggestion', 'noun'): (
        ('a817266f973efa7bd02e1621', '3434e53227f7802c203f046c', 'a58883db76ec6ca7bf3c8f7d'),
    ),
    ('sure', 'adj'): (
        ('cea8d76e4fffbe5e0452bfc0', '27f867f41a6ea3f20b22fc17', '28aba747ac7701a77cb79329'),
        ('fd65ffc2e0f686088eb167ad', '27f867f41a6ea3f20b22fc17', '28aba747ac7701a77cb79329'),
    ),
    ('temporal', 'adj'): (
        ('2e26dd1f04d48c972fbe06d7', '1cb28c3704428d4fec55464b', None),
    ),
    ('terror', 'noun'): (
        ('c3b3ae3325c19e6af910a6bc', '012a80b3dc12c0bf18879061', 'bb73bb40877e58fbacaa86e4'),
    ),
    ('third', 'noun'): (
        ('0b453a03191efb6899a7fbcb', '1fab008d6acf673c4c880592', None),
    ),
    ('time', 'noun'): (
        ('36e913fc851c7bf2a03a4bce', '5b3d374b48467f3937cb4a7d', '180176f55fde286abe036a44'),
    ),
    ('title', 'noun'): (
        ('e49a8149251de91124e6812a', '9394dba4a78510dd2960bf3d', 'dceb3f14d438a83070b15eee'),
    ),
    ('tongue', 'noun'): (
        ('ccfaa5c354b0b88c7414e137', '9ed2d4f552855b97c7efa206', None),
        ('ccfaa5c354b0b88c7414e137', 'c3d604b6383bfbf323c1bba3', 'aeb9842e1ef1a02d1f08b918'),
    ),
    ('trade', 'noun'): (
        ('23bf5e30dd2dd0ec429b620f', 'c56abdb315906ac53c1ec46c', None),
    ),
    ('trial', 'noun'): (
        ('50b2bfc10010ce533320384a', '8650dc42afa72d6b92516c6f', None),
    ),
    ('tuition', 'noun'): (
        ('b2fb2215d83040b89584186d', '56596685831a1362e7b19c55', '09393b6f449bab9c800bc842'),
    ),
    ('ultimate', 'adj'): (
        ('ec66c3f6e3923e9d94db9284', 'd819a8db888e45ab6d773f30', '2946c1923e39b30d4f8a0993'),
    ),
    ('vacation', 'noun'): (
        ('beff559e8b8b7e7cfe60bf3c', 'd70bc8e5d3cbe8b7cea7b401', '8f85339b624f2b47703b823d'),
    ),
    ('viscera', 'noun'): (
        ('5a8b3fe0a3b7192f28efd691', 'cf722129f97db36f512140dc', '80fef49838490cd7f1ea9b96'),
    ),
    ('washout', 'noun'): (
        ('855675fce9d80805f79f88e8', '5dda4dd24458ea3b62c918d2', '826f20b56bf96a73d94a9754'),
    ),
    ('week', 'noun'): (
        ('fe1385806d4e98cf0c410b58', '75ee9102abd6c1586ab6ab46', '7171472afdfae91fc6684ac1'),
    ),
    ('while', 'noun'): (
        ('ddccb1c2c100ea0e2c952489', 'ebaa4c6479bc44ecc8cbd4f1', 'ca918f08cb451e8906a9e24b'),
    ),
    ('wish', 'noun'): (
        ('df211b7a203d7cb526332746', '63240bad847eab921d2b1a93', '27f6425386a44a73b5375682'),
    ),
    ('writing', 'noun'): (
        ('a5fded6197cda40232dcd8b4', 'abb1cc0b27309a5423b1e119', '28053a34f06b0f278741e0fa'),
    ),
    ('zilch', 'noun'): (
        ('1a4b99b046c5f49558c46bb2', 'e97d30f4f813b88b79a705fc', 'b566a8f10e4c7cf214013335'),
    ),
}
