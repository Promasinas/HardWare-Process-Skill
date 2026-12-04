---
name: easyeda-hardware-design
description: 浣跨敤 LC CLI 鎸夊彲杩芥函鐨勯樁娈垫祦绋嬪畬鎴愬槈绔嬪垱 EDA 鍘熺悊鍥捐璁★紝浠庢妧鏈皟鐮斻€佹ā鍧楀垝鍒嗗拰鍣ㄤ欢閫夊瀷鎺ㄨ繘鍒扮綉琛ㄤ笌鍘熺悊鍥炬牎楠屻€傞€傜敤浜庨渶瑕佸畬鏁寸‖浠惰璁℃祦绋嬩笌楠屾敹璁板綍鐨勪换鍔★紱涓嶈鐩?PCB 甯冨眬甯冪嚎銆佸浐浠躲€佺粨鏋勮璁℃垨鐢熶骇璁よ瘉銆?
---

# EasyEDA Hardware Design

鎸夌紪鍙烽樁娈垫帹杩涚‖浠跺師鐞嗗浘璁捐锛屽苟鎶婃瘡涓€姝ョ殑杈撳叆銆佷骇鐗┿€佽瘉鎹笌妫€鏌ョ粨璁虹暀鍦ㄥ伐绋嬬洰褰曚腑銆?

## 寮€濮嬪墠

1. 璇诲彇 [constitution.md](constitution.md)锛岀‘璁ゆ祦绋嬬害鏉熴€佷骇鐗╀綅缃拰杩斿伐瑙勫垯銆?
2. 灏嗘湰 skill 鐩綍瑙嗕负鍙瑙勮寖锛涙墍鏈夎璁′骇鐗╁啓鍏ョ洰鏍囧伐绋嬬殑 `steps/NN-<step>/`锛屾祦绋嬫棩蹇楀啓鍏?`log/worklog.md`銆?

## 目标

作为技能入口，告诉 agent 如何读取宪章、按步骤路由执行，并只用结构化证据判定结论。

3. 浠庣洰鏍囧伐绋嬬幇鏈夌姸鎬佺‘瀹氬綋鍓嶆楠ゃ€傛病鏈夋湁鏁堟鏌ヨ褰曟椂浠庢楠?00 寮€濮嬶紱涓嶅緱鍑璇濊蹇嗚瀹氬墠搴忔楠ゅ凡閫氳繃銆?
4. LC CLI 鐨勫畨瑁呫€佽繛鎺ャ€佸懡浠ゅ拰 API 浠?`easyeda-cli` skill锛堝宸插畨瑁咃級鍙婂鎴风瀹為檯缁撴瀯鍖栬緭鍑轰负鍑嗐€備緷璧栫己澶辨垨杩炴帴涓嶆弧瓒虫楠?00 鏃讹紝鎶ュ憡闃诲锛屼笉寰楄烦杩囥€?

## 鎵ц褰撳墠姝ラ

- 鍙鍙栧綋鍓嶆楠ょ殑 `spec.md`銆乣rules.md`锛屼互鍙婂叾涓槑纭寚鍚戠殑鐩稿叧瀛愭楠ゆ枃浠跺拰涓婃父浜х墿锛涗笉瑕佷竴娆″姞杞芥墍鏈夋楠ゃ€?
- 涓ユ牸鎵ц鈥滃墠缃鏌?鈫?鎵ц 鈫?妫€鏌モ€濄€傛墽琛屼腑鐨勮剼鏈垨鑷鍙敓鎴愯瘉鎹紝涓嶆浛浠ｆ楠ょ骇妫€鏌ョ粨璁恒€?
- 妫€鏌ョ粨璁哄彧鑳芥槸鈥滈€氳繃鈥濇垨鈥滆繑宸モ€濄€傝繑宸ラ』瀹氫綅鏍瑰洜姝ラ锛屽苟鎸夊绔犱粠鏍瑰洜姝ラ閲嶆柊鎺ㄨ繘銆?
- 缁撹浣跨敤缃戣〃銆佸潗鏍囥€佸寘鍥寸洅銆佹帴鍙ｈ繑鍥炲€煎拰鑴氭湰鎶ュ憡绛夌粨鏋勫寲璇佹嵁锛涙埅鍥惧彧鐢ㄤ簬浜哄伐鍙傝€冦€?
- 浠呭湪鐢ㄦ埛瑕佹眰鏃舵彃鍏ヤ汉宸ュ鏍革紝骞舵寜瀹珷璁板綍缁撴灉銆?

## 姝ラ璺敱

| 姝ラ | 瑙勮寖鍏ュ彛 | 鐩殑 |
| --- | --- | --- |
| 00 | [steps/00-env-ready/spec.md](steps/00-env-ready/spec.md) | 楠岃瘉 LC CLI銆佽繛鎺ヤ笌鑳藉姏杈圭晫 |
| 01 | [steps/01-tech-research/spec.md](steps/01-tech-research/spec.md) | 鏁寸悊璧勬枡骞跺舰鎴愭妧鏈柟妗?|
| 02 | [steps/02-module-design/spec.md](steps/02-module-design/spec.md) | 鍒掑垎妯″潡銆佹帴鍙ｅ拰鍊欓€夋嫇鎵?|
| 03 | [steps/03-key-part-selection/spec.md](steps/03-key-part-selection/spec.md) | 鎸夋ā鍧楅€夋嫨閲嶈鍣ㄤ欢 |
| 04 | [steps/04-chip-docs/spec.md](steps/04-chip-docs/spec.md) | 鏀堕泦骞舵彁鐐间富瑕佽姱鐗囨枃妗?|
| 05 | [steps/05-peripheral-design/spec.md](steps/05-peripheral-design/spec.md) | 瀹氫箟鍛ㄥ洿鍣ㄤ欢瑙勬牸鍜屾ā鍧楀唴缃戣〃 |
| 06 | [steps/06-schematic-drawing/spec.md](steps/06-schematic-drawing/spec.md) | 琛ュ叏妯″潡闂磋繛鎺ュ苟鍚堝苟缃戣〃 |
| 07 | [steps/07-schematic-design/spec.md](steps/07-schematic-design/spec.md) | 缁樺埗骞舵牎楠屽師鐞嗗浘 |

鍑犱綍鏍￠獙宸ュ叿鐨勮緭鍏ヨ緭鍑轰笌閫€鍑虹爜瑙?[utils/README.md](utils/README.md)銆?



