import sys
from vids import *
ADS2 = Video("ads2", "audio/ads2.mp3", [(0, 3.4, a1), (3.4, 5.2, a2), (5.2, 10.3, a3), (10.3, 12.65, a4),
                                       (12.65, 15.95, a5), (15.95, 18.75, slogan((0.2, 1.26, 2.17))),
                                       (18.75, 23.5, cta("y haz que tu publicidad *rinda*"))], 23.5)
WEB2 = Video("web2", "audio/web2.mp3", [(0, 4.4, w1), (4.4, 8.3, w2), (8.3, 13.85, w3), (13.85, 16.3, w4),
                                       (16.3, 19.15, slogan((0.24, 1.31, 2.27))),
                                       (19.15, 24.0, cta("y estrena la web *que mereces*"))], 24.0)
for v in (ADS2, WEB2):
    for i in range(len(v.scenes)):
        v.render_scene(i, "out")
