#!/usr/bin/env python3
"""Sépare chaque planche (756x1344) en fond + éléments animables. Usage : elements.py PLANCHES ASSETS lama.pt
PLANCHES : b1.jpg … b7.jpg. Les éléments sont listés du dessus vers le dessous."""
import json, sys
import numpy as np, torch, cv2
from PIL import Image
from scipy.ndimage import binary_fill_holes
SRC, OUT, MODEL = sys.argv[1:4]
net = torch.jit.load(MODEL, map_location="cpu").eval()

def R(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def P(x, y): return R(x - 17, y - 22, x + 17, y + 25)

B = {
 1: [("presenter", [(515,655),(535,620),(575,606),(615,618),(640,648),(645,690),(638,732),(618,762),(612,782),(662,796),(708,822),(722,880),(740,935),(748,990),(738,1028),(706,1048),(676,1058),(672,1150),(678,1344),(472,1344),(470,1150),(470,1060),(476,1035),(480,1000),(478,1012),(438,1008),(402,976),(362,922),(318,902),(268,862),(264,835),(290,831),(345,846),(385,866),(420,880),(442,862),(468,813),(498,788),(532,774),(535,745),(518,722),(511,690)]),
     ("box1", R(192,548,278,628)), ("box2", R(90,590,185,672)), ("box3", R(68,688,155,768)), ("phone", R(290,570,354,648)),
     ("receipt", R(424,580,488,652)), ("calc", R(326,642,410,730)), ("cash1", R(18,778,90,838)), ("cash2", R(356,780,427,840)),
     ("moto", R(38,840,192,1038)), ("clock", R(484,527,543,586)), ("pin", R(558,510,617,578)), ("jbox", R(630,530,707,604)),
     ("bag", R(660,613,727,684)), ("title", R(55,185,695,500))],
 2: [("store", R(190,608,382,797)), ("parcel", R(452,396,608,563))]
    + [(f"pin{i}", P(*c)) for i, c in enumerate([(69,712),(124,716),(171,600),(221,805),(339,540),(400,578),(506,634),(475,697),(597,773),(479,822),(614,935),(332,907),(251,918),(188,938)])]
    + [("title", R(70,155,694,252))],
 3: [("badge", R(250,105,512,250)), ("title", R(0,288,756,508)),
     ("tag2", [(340,975),(385,765),(420,738),(505,708),(526,665),(562,652),(602,670),(596,712),(655,725),(680,760),(632,1045),(596,1068),(558,1062)]),
     ("tag1", [(84,695),(108,662),(156,622),(144,585),(163,564),(202,564),(230,598),(236,612),(345,606),(376,630),(403,886),(388,920),(174,960),(136,942)]),
     ("coin1", R(412,592,498,675)), ("coin2", R(252,985,330,1065)), ("check", R(348,1045,398,1088)), ("pill", R(70,1160,688,1242))],
 4: [("parcelC", R(430,716,552,820)), ("parcelA", R(360,376,480,484)), ("phone", R(510,386,610,508)), ("calc", R(590,498,692,608)),
     ("parcelB", R(468,603,564,688)), ("moto", R(566,633,708,742)),
     ("c1", R(66,793,376,1022)), ("c2", R(392,793,700,1022)), ("c3", R(66,1040,376,1272)), ("c4", R(392,1040,700,1272)),
     ("man", [(155,362),(183,334),(240,330),(290,352),(300,400),(296,442),(278,484),(292,503),(334,523),(358,596),(385,586),(423,556),(443,521),(500,517),(535,533),(524,558),(486,594),(458,634),(424,702),(388,748),(336,742),(336,800),(62,800),(62,696),(68,686),(80,598),(102,552),(148,516),(186,493),(156,447),(150,400)]),
     ("title", R(60,70,700,305))],
 5: [("parcel", R(76,744,276,924)), ("promo", [(392,582),(690,603),(674,870),(368,845)]),
     ("formation", [(108,458),(418,434),(438,692),(134,724)]), ("stats", [(205,834),(515,824),(530,1082),(224,1100)]),
     ("small", R(550,893,640,972)), ("arrow", R(440,432,614,582)), ("title", R(90,165,668,398))],
 6: [("ok1", R(381,723,431,773)), ("ok2", R(394,786,444,836)), ("ok3", R(407,850,457,900)), ("ok4", R(421,913,471,963)),
     ("hand", R(492,812,670,958)), ("parcel", R(141,436,292,576)), ("label", R(350,455,528,592)),
     ("coin1", R(556,478,647,570)), ("coin2", R(601,578,665,630)), ("coin3", R(546,1003,642,1080)),
     ("cash1", R(591,630,710,732)), ("cash2", R(578,783,705,878)), ("cash3", R(54,852,182,962)),
     ("calendar", [(112,1002),(144,645),(188,594),(300,580),(420,550),(505,545),(545,580),(580,588),(638,958),(604,986),(215,1068),(146,1046)]),
     ("title", R(95,192,665,368))],
 7: [("lockup", R(228,108,528,222)), ("ready", R(150,1090,605,1155)), ("millions", R(155,434,252,478)),
     ("button", R(62,925,708,1088)), ("box", R(548,732,718,885)),
     ("i1", R(52,482,168,622)), ("i2", R(146,318,260,432)), ("i3", R(318,258,438,420)), ("i4", R(495,318,612,480)), ("i5", R(582,482,708,642)),
     ("presenter", [(322,490),(342,452),(385,434),(422,442),(444,473),(450,520),(434,565),(458,588),(503,602),(524,700),(535,745),(532,802),(508,834),(474,854),(470,955),(283,955),(280,852),(282,832),(296,814),(296,810),(262,806),(224,788),(184,762),(138,728),(96,694),(80,660),(92,640),(152,640),(174,678),(204,700),(262,722),(292,694),(298,640),(298,597),(352,577),(326,540)])],
}

def lama(img, mask):
    h, w = mask.shape
    pad = lambda a: np.pad(a, [(0, (8 - h % 8) % 8), (0, (8 - w % 8) % 8)] + [(0, 0)] * (a.ndim - 2), mode="reflect")
    x = torch.from_numpy(pad(img).transpose(2, 0, 1)[None].copy()).float() / 255
    m = torch.from_numpy(pad(mask)[None, None].copy()).float()
    with torch.no_grad():
        y = net(x, m)[0].permute(1, 2, 0).numpy()
    y = np.clip(y * 255, 0, 255).astype(np.uint8)[:h, :w]
    return np.where(mask[..., None] > 0, y, img)

def crop_lama(img, mask, ctx=90):
    """LaMa sur la seule zone utile (beaucoup plus rapide)."""
    if not mask.any(): return img
    x, y, w, h = cv2.boundingRect(mask)
    y0, y1, x0, x1 = max(0, y - ctx), min(img.shape[0], y + h + ctx), max(0, x - ctx), min(img.shape[1], x + w + ctx)
    out = img.copy()
    out[y0:y1, x0:x1] = lama(img[y0:y1, x0:x1], mask[y0:y1, x0:x1])
    return out

# marge autour du contour (ombres, bordures) : large pour les grandes formes isolées
def margin(name):
    return 27 if name.startswith(("c1", "c2", "c3", "c4", "tag", "formation", "stats", "promo", "calendar", "title", "presenter", "man", "button", "lockup", "badge", "pill", "ready", "store", "i")) else 11

def smooth(img, mask):
    """Remplissage progressif (pyramide) à partir des pixels voisins."""
    def fill(c, w):
        if min(w.shape) <= 2 or w.min() > 0.999:
            avg = c.sum((0, 1)) / max(w.sum(), 1e-6)
            return np.where(w[..., None] > 1e-6, c / np.maximum(w, 1e-6)[..., None], avg)
        size = (w.shape[1] // 2, w.shape[0] // 2)
        low = fill(cv2.resize(c, size, interpolation=cv2.INTER_AREA), cv2.resize(w, size, interpolation=cv2.INTER_AREA))
        up = cv2.resize(low.astype(np.float32), (w.shape[1], w.shape[0]))
        return c + up * (1 - w)[..., None]
    w = 1 - mask.astype(np.float32)
    out = fill(img.astype(np.float32) * w[..., None], w)
    soft = cv2.GaussianBlur(out.astype(np.float32), (31, 31), 0)
    return np.where(mask[..., None] > 0, np.clip(soft, 0, 255), img).astype(np.uint8)

meta = {}
for n, items in B.items():
    img = np.array(Image.open(f"{SRC}/b{n}.jpg").convert("RGB"))
    holes = []
    for name, poly in items:
        m = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
        k = margin(name)
        holes.append((name, m, cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))))
    union = np.zeros(img.shape[:2], np.uint8)
    for _, _, hole in holes: union |= hole
    if n in (3, 5, 6):
        bg = smooth(img, union)
    elif n == 4:  # en-tête orange au bord net, puis dégradé crème en dessous
        yy, xx = np.mgrid[0:img.shape[0], 0:756]
        header = yy < 419 - xx * 115 / 756
        bg = smooth(img, (union | header.astype(np.uint8)))
        orange = np.median(img[header & (union == 0)], axis=0).astype(np.uint8)
        bg[header] = np.where(union[header][:, None] > 0, orange, img[header])
    else:
        bg = lama(img, union)
    Image.fromarray(bg).save(f"{OUT}/b{n}_bg.png")
    meta[n] = {}
    above = np.zeros(img.shape[:2], np.uint8)
    for name, m, hole in holes:
        hidden = above & hole
        work = crop_lama(img, above) if hidden.any() else img  # reconstruit ce que masque l'élément du dessus
        diff = np.abs(work.astype(int) - bg.astype(int)).max(axis=2)
        a = ((diff > 16) & (hole > 0)).astype(np.uint8)
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        a = (binary_fill_holes(a) & (hole > 0)).astype(np.uint8) * 255
        a = cv2.GaussianBlur(a, (3, 3), 0)
        x, y, w, h = cv2.boundingRect(hole)
        Image.fromarray(np.dstack([work, a])[y:y + h, x:x + w]).save(f"{OUT}/b{n}_{name}.png")
        meta[n][name] = [x, y, w, h]
        above |= cv2.dilate(m, np.ones((7, 7), np.uint8))
    print("planche", n, len(items), flush=True)
open(f"{OUT}/meta.js", "w").write("window.M=" + json.dumps(meta) + ";")
