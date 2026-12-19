// Shared silhouettes and intermediate revisions, indexed by representative hull.
const designs = {
  "01": [
    [
      "尖艏从主甲板向前伸出，十三对舰艇围绕母舰编队。",
      "A pointed bow extends beyond the flight deck. Thirteen pairs of ships form up around the mothership."
    ],
    [
      "R10 将尖艏改成双平头。B47 至 B48 沿两层弧形后甲板铺设错相导光带。",
      "R10 split the bow into two blunt extensions. B47 and B48 added offset light sequences along the two curved aft decks."
    ]
  ],
  "14": [
    [
      "沿着红白识别带观察前缘。八艘护卫舰的翼尖长度和后掠角各有不同。",
      "Follow the red and white stripes along the leading edge. Wing length and sweep vary across the eight escorts."
    ],
    [
      "对照翼根、舱门和翼面接缝。下一轮会为每艘护卫舰安排不同的检修状态。",
      "Look at the wing roots, hatches and panel seams before each escort gets its own maintenance history."
    ]
  ],
  "06": [
    [
      "短楔形机身包住双喷口。红色弧带从背部向两侧收拢。",
      "A short wedge encloses twin nozzles. A curved red band wraps around the hull."
    ],
    [
      "比较两艘侦察舰的尾部宽度。后续的分瓣隔热衬会沿两条喷流轴线安装。",
      "Compare the two scouts at the stern. The next pass fits segmented thermal liners around the two exhaust axes."
    ]
  ],
  "08": [
    [
      "长楔形舰艏向后逐渐展开，两侧是橙色肩甲。",
      "The long wedge widens from the bow to a pair of orange shoulder plates."
    ],
    [
      "从肩甲向后看换热区。08 和 17 号在这里共用相近的轮廓。",
      "Trace the shoulders back to the heat exchangers. Hulls 08 and 17 still share a similar outline here."
    ]
  ],
  "15": [
    [
      "宽阔的横梁架在两条平行舰体之间，中央留出贯通的空隙。",
      "A broad crossbeam spans two parallel hulls, leaving a channel between them."
    ],
    [
      "观察双体之间的连接段。下一轮会在这里区分封闭和开盖两种检修状态。",
      "Look at the bridge between the hulls before the two ships get open and closed service panels."
    ]
  ],
  "22": [
    [
      "三叉形舰体靠两道狭长的空隙分出中央与两翼。",
      "Two long gaps separate the central body from the outer arms of this three-pronged ship."
    ],
    [
      "两侧翼根保留旋转结构。可对照 22 和 23 号受光一侧的轮廓。",
      "Both wing roots retain their pivots. Compare the lit edges on hulls 22 and 23."
    ]
  ],
  "10": [
    [
      "四艘补给舰共用低平的舰艏和长条形货运平台。",
      "Four supply ships share a low bow and an elongated cargo platform."
    ],
    [
      "",
      ""
    ]
  ],
  "20": [
    [
      "从环阵中轴伸出两根长叉，环缘成为侧视时最醒目的轮廓。",
      "Twin prongs project from the axis of a ring that dominates the side view."
    ],
    [
      "沿环阵内圈寻找识别灯和检修盖。这一版保留了较亮的环形光带。",
      "Follow the inner ring to find the beacon and access panels. The light strip is still bright in this pass."
    ]
  ],
  "24": [
    [
      "低矮的舰桥和贯穿舰身的金线强调长轴。",
      "A low bridge and long gold lines emphasize the length of the hull."
    ],
    [
      "R9 将战列舰缩小 30%，R10 随母舰改艏再缩短约 6.8%。各图独立取景。",
      "R9 scaled the battleships down by 30%. The new mothership bow prompted a further 6.8% cut in length in R10. Each view is framed independently."
    ]
  ],
  "27": [
    [
      "上下延伸的双桅穿过开放环阵，形成舰队中少见的纵向轮廓。",
      "Two masts pass through an open ring, giving these ships a distinctive vertical silhouette."
    ],
    [
      "沿主桅找到环缘附近的 C08 舱门。此时两舰都保留舱外作业设备。",
      "Find hatch C08 near the ring on the main mast. Both ships still carry equipment for work outside the hull."
    ]
  ]
};

// Chinese and English strings use indices 0 and 1. Empty names denote uncredited hulls.
const ships = [
  {"id": "01", "design": "01", "role": ["母舰", "Mothership"], "name": ["天权", "Tianquan"], "object": "Mothership", "detail": ["检修臂", "Service arm"], "note": ["第 131 帧，探头先抬升越过翻盖撑杆，腕部始终朝下。", "At frame 131 the probe rises over the hatch strut while the wrist keeps pointing down."], "pair": ["B51", "B52"]},
  {"id": "02", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort", "detail": ["日检封盖", "Inspection cover"], "note": ["翼根检修井保持关闭。沿盖板边缘可见起吊耳和闭锁标记。", "The wing-root bay stays shut. Look for lifting eyes and locking marks along the rim."], "pair": ["B49", "B50"]},
  {"id": "03", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.001", "detail": ["双扇舱门", "Twin doors"], "note": ["暖色灯条照亮浅色双扇门，锁环旁留下旋转擦痕。", "A warm strip lights the pale double doors. The locking ring leaves curved scuffs."], "pair": ["B49", "B50"]},
  {"id": "04", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.002", "detail": ["检验蒙皮", "Panel inspection"], "note": ["两种灰度的蒙皮沿翼缝拼接，红色标记带横跨修补区。", "Two shades of skin meet along the wing seam. A red stripe crosses the repair."], "pair": ["B49", "B50"]},
  {"id": "05", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.003", "detail": ["检修井", "Service bay"], "note": ["翼根盖板撑开，露出盖内工作灯、冷却片和线束。可与 02 号对照。", "An open cover reveals a work light, cooling fins and wiring. Compare the closed bay on hull 02."], "pair": ["B49", "B50"]},
  {"id": "06", "design": "06", "role": ["侦察舰", "Scout"], "name": ["影楔", "Yingxie"], "object": "Scout", "detail": ["下视传感器", "Sensor calibration"], "note": ["舰腹翻盖打开进行校准，工作灯照着插接端子、线夹和下视光学座。", "An open belly hatch exposes the connectors, cable clips and downward-facing optics during calibration."], "pair": ["B49", "B50"]},
  {"id": "07", "design": "06", "role": ["侦察舰", "Scout"], "name": ["", ""], "object": "Scout.001", "detail": ["腹部隔热板", "Heat shields"], "note": ["六片隔热板中有两片刚更换，浅灰表面带有红色验收线。", "Two of the six belly shields have been replaced. Red inspection marks cross the pale new panels."], "pair": ["B49", "B50"]},
  {"id": "08", "design": "08", "role": ["攻击舰", "Attack Ship"], "name": ["烬脊", "Jinji"], "object": "Attack.08", "detail": ["热循环", "Heat cycling"], "note": ["旧换热盒保留陶瓷片和铜管，尾部的金属因反复受热而变色。", "Ceramic tiles and copper pipes remain on the old exchanger. Repeated heating has tinted the metal aft."], "pair": ["B49", "B50"]},
  {"id": "09", "design": "10", "role": ["补给舰", "Supply Ship"], "name": ["", ""], "object": "Supply", "detail": ["系留工具", "Tethered tool"], "note": ["扳手套住夹具的六角头，握柄末端通过止脱扣系在锚点上。", "A wrench fits the hex head of the clamp. A safety clip tethers its handle to the anchor."], "pair": ["B49", "B50"], "cargo": ["B46 打开工具舱，盖板内侧的暖光照向维修夹具。", "B46 opened the tool bay. Warm light from the lid falls on the service clamp."]},
  {"id": "10", "design": "10", "role": ["补给舰", "Supply Ship"], "name": ["息壤", "Xirang"], "object": "Supply.001", "detail": ["储罐鞍座", "Tank saddles"], "note": ["罐箍下缘露出连续的金属接触带，磨损集中在鞍座和锁紧件。", "A strip of bare metal follows the bottom of each strap. Wear gathers around the saddles and locks."], "pair": ["B49", "B50"], "cargo": ["B46 在背部安装双储罐，端部法兰和外露管道清晰可辨。", "B46 added twin tanks with exposed pipes and end flanges."]},
  {"id": "11", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.004", "detail": ["通道副锁", "Secondary lock"], "note": ["深色面板和冷色状态灯与 03 号相呼应。磨痕集中在锁环和前缘。", "Dark panels and cool indicators distinguish this door from hull 03. Scuffs follow the locking ring and leading edge."], "pair": ["B49", "B50"]},
  {"id": "12", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.005", "detail": ["待机散热", "Cooling cycle"], "note": ["第 985 帧，两列百叶随温度升高转动。每列 12 片，边缘带黄色限位标记。", "At frame 985 two rows of 12 louvers pivot as the temperature rises. Yellow marks show the travel limits."], "pair": ["B51", "B52"]},
  {"id": "13", "design": "14", "role": ["护卫舰", "Escort"], "name": ["", ""], "object": "Escort.006", "detail": ["短翼补板", "Wing repair"], "note": ["短翼增加浅色返修板、蓝色修补条和一小段接触磨痕。", "A pale patch panel, blue repair strip and short rub mark appear on the stub wing."], "pair": ["B49", "B50"]},
  {"id": "14", "design": "14", "role": ["护卫舰", "Escort"], "name": ["赤鳐", "Chiyao"], "object": "Escort.007", "detail": ["分列开启", "Staggered louvers"], "note": ["第 2245 帧，两列各 9 片百叶依次开启，逐渐露出下方的换热芯。", "At frame 2245 two rows of nine louvers open in sequence, exposing the exchanger core."], "pair": ["B51", "B52"]},
  {"id": "15", "design": "15", "role": ["攻击舰", "Attack Ship"], "name": ["开阳", "Kaiyang"], "object": "Attack.15", "detail": ["双体封板", "Sealed bridge"], "note": ["双体连接段装上封板，三条管线分别用夹具固定在横梁上。", "A cover seals the bridge. Separate clamps hold three pipes against the crossbeam."], "pair": ["B49", "B50"]},
  {"id": "16", "design": "15", "role": ["攻击舰", "Attack Ship"], "name": ["", ""], "object": "Attack.16", "detail": ["接线井", "Wiring bay"], "note": ["右侧盖板掀起，工作灯照亮接线井、浅色支承板和横梁。", "The right cover opens. A work light picks out the wiring bay, pale support plate and beam."], "pair": ["B49", "B50"]},
  {"id": "17", "design": "08", "role": ["攻击舰", "Attack Ship"], "name": ["", ""], "object": "Attack.17", "detail": ["肩部返修", "Shoulder repair"], "note": ["浅色换热盒替换了旧件。和 08 号相比，热变色区域明显缩小。", "A pale replacement exchanger shows less heat staining than the older unit on hull 08."], "pair": ["B49", "B50"]},
  {"id": "18", "design": "10", "role": ["补给舰", "Supply Ship"], "name": ["", ""], "object": "Supply.002", "detail": ["货箱锁杆", "Cargo locks"], "note": ["箱角、压把与固定杆留下装卸擦痕，背光面增加暖色反光。", "Loading leaves wear on the corners, handles and locking bars. Warm reflections reveal the shaded side."], "pair": ["B49", "B50"], "cargo": ["B46 用高货箱抬升背部轮廓。观察箱角和锁杆。", "A tall container raised the roofline in B46. Look for the corner fittings and locking bars."]},
  {"id": "19", "design": "10", "role": ["补给舰", "Supply Ship"], "name": ["", ""], "object": "Supply.003", "detail": ["舰腹挂点", "Cargo mounts"], "note": ["从下方观察六组挂点。夹爪、弧形接触带和滑轨标示货物进出方向。", "Six mounts sit beneath the hull. Claws, curved wear marks and rails trace the path of the cargo."], "pair": ["B49", "B50"], "cargo": ["B46 保留低背，把装卸机构移到舰腹。", "B46 kept the deck low and placed cargo fittings underneath the hull."]},
  {"id": "20", "design": "20", "role": ["行星轨道炮", "Planetary Orbital Cannon"], "name": ["天枢", "Tianshu"], "object": "Watch", "detail": ["识别灯座", "Beacon mount"], "note": ["双梁、支脚和隔振垫填上识别灯下方的空隙，电缆沿支架接入。", "Twin beams, feet and damping pads bridge the gap beneath the beacon. The cable follows the bracket."], "pair": ["B48", "B49"]},
  {"id": "21", "design": "20", "role": ["行星轨道炮", "Planetary Orbital Cannon"], "name": ["", ""], "object": "Watch.001", "detail": ["环阵检修", "Ring service"], "note": ["内圈拆开相邻盖板，撑杆下方露出散热片、铜色接口和跨接线。", "Two adjacent panels open on the inner ring. Fins, copper connectors and a jumper cable sit below the strut."], "pair": ["B48", "B49"]},
  {"id": "22", "design": "22", "role": ["攻击舰", "Attack Ship"], "name": ["星戟", "Xingji"], "object": "Attack.22", "detail": ["翼根承板", "Wing-root plate"], "note": ["新承板围绕原来的转轴安装，冷色反光勾出翼根后缘。", "A replacement plate surrounds the original pivot. Cool reflections trace the rear edge of the wing root."], "pair": ["B49", "B50"]},
  {"id": "23", "design": "22", "role": ["攻击舰", "Attack Ship"], "name": ["", ""], "object": "Attack.23", "detail": ["分段散热片", "Segmented fins"], "note": ["翼根保留旧散热片和检修标记，后缘的反光比 22 号偏暖。", "The old fins retain their service markings. Reflections along the trailing edge are warmer than on hull 22."], "pair": ["B49", "B50"]},
  {"id": "24", "design": "24", "role": ["战列舰", "Battleship"], "name": ["天璇", "Tianxuan"], "object": "Vigil.24", "detail": ["三号闸交班", "Gate three"], "note": ["24 号保留工具车、瓶组和软线。同型舰 26 号已收工，门扇合拢。", "A tool cart, cylinders and hoses are still in place on hull 24. On sister ship 26 the shift has ended and the doors are shut."], "pair": ["B52 · 24", "B52 · 26"]},
  {"id": "25", "design": "27", "role": ["通讯舰", "Communications Ship"], "name": ["", ""], "object": "Relay.25", "detail": ["舱外作业", "External service"], "note": ["25 号的脐带缆仍接在 C08 舱门旁。同型舰 27 号已收回线缆，露出接线盘。", "The umbilical remains attached beside hatch C08 on hull 25. Sister ship 27 has stowed the cable, revealing the connector panel."], "pair": ["B52 · 25", "B52 · 27"]},
  {"id": "26", "design": "24", "role": ["战列舰", "Battleship"], "name": ["", ""], "object": "Vigil.26", "detail": ["三号闸收工", "Gate shutdown"], "note": ["工具车和气瓶撤走，闸门合拢并加装四组锁紧器。右门换上隔热板。", "The cart and cylinders are gone. Four sets of locks secure the doors. A new heat shield covers the right door."], "pair": ["B48", "B49"]},
  {"id": "27", "design": "27", "role": ["通讯舰", "Communications Ship"], "name": ["白鹭", "Bailu"], "object": "Relay.27", "detail": ["C08 封舱", "Hatch C08"], "note": ["脐带缆和气瓶箱撤走，卡座和接线盘留在原位。B52 又为舱门加入滑动和闭锁动作。", "The umbilical and cylinders are removed, leaving the mount and connector panel. B52 adds the sliding and locking sequence."], "pair": ["B48", "B49"]}
];
