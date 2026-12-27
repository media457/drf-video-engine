# build_captions.py (Vaynah video 2): English captions, Every Word Capitalised.
# VO lines timed to the measured speech phrases of each Alistair file; Tasneem subtitled in the calm style;
# each child's thank-you gets its English line in the calm style. Writes tpl/captions.json.
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'eng'))
from timeline import VO_AT, TAS_AT, TAS_A, S, END
VO = {
 1: [(0.09, 3.28, "In North Gaza, Winter Doesn't Knock On The Door.", "Winter"), (3.77, 6.11, "It Comes In Through The Walls Of A Tent.", "Tent.")],
 2: [(0.12, 1.74, "Children Wait In The Cold,", "Cold,"), (1.98, 4.40, "In Clothes Far Too Thin For The Season.", "Thin")],
 3: [(0.25, 3.34, "But This Winter, Warmth Came From Far Away.", "Warmth"), (3.77, 6.43, "From Norway, From The People Of Vaynah.", "Vaynah.")],
 4: [(0.09, 2.25, "Every Piece Was Sorted By Hand.", "Hand."), (2.68, 5.29, "Every Kit Was Built, Piece By Piece,", "Piece"), (5.47, 7.89, "From Warm Clothes To New Shoes.", "Shoes.")],
 5: [(0.12, 2.38, "One Hundred Complete Winter Kits …", "Kits"), (2.65, 4.29, "For One Hundred Children.", "Children.")],
 6: [(0.09, 1.80, "Every Name Was Written Down,", "Name"), (2.14, 4.36, "So That No Child Would Be Missed.", "Child")],
 7: [(0.09, 2.77, "Then Came The Moment That Matters Most.", "Moment")],
 8: [(0.16, 2.38, "A Jacket, Closed Against The Wind.", "Wind."), (3.04, 5.93, "New Shoes, Tied One Knot At A Time.", "Shoes,")],
 9: [(0.16, 3.28, "No Child Was Left Behind. Not One.", "Child")],
 10: [(0.12, 3.32, "One Hundred Children, Warm Tonight.", "Warm")],
 11: [(0.12, 1.84, "Thank You, Vaynah Norway.", "Vaynah"), (2.24, 4.28, "Your Kindness Reached Gaza.", "Gaza.")],
}
TAS = [(0.66, 3.04, "Because We Believe That Warmth Is A Human Right,"),
       (3.42, 6.88, "And A Helping Hand In Times Of Hardship"),
       (7.29, 9.47, "Is The Most Beautiful Gift We Can Give."),
       (9.94, 14.02, "Today Is Thursday, 24 December 2026."),
       (14.49, 18.31, "Despite All The Suffering Faced By Displaced People,"),
       (18.78, 20.42, "Especially In Winter Clothing,"),
       (21.98, 24.60, "From The Heart Of North Gaza,"),
       (24.60, 27.36, "We Continue Our Humanitarian Project,"),
       (27.70, 29.67, "Distributing Winter Clothes To Children In Gaza,"),
       (30.07, 31.43, "To Ease Their Suffering."),
       (31.80, 35.91, "This Project Aims To Draw A Smile And Bring Happiness"),
       (36.44, 39.39, "To 100 Children In The Gaza Strip."),
       (39.86, 42.88, "Made Possible By The Generous Donations Of Vaynah Norway."),
       (43.26, 45.38, "Be A Partner.")]
THX = {'IMG_7874': "Thank You, Vaynah! I Love You!", 'IMG_7875': "Thank You, Vaynah!", 'IMG_7869': "Thank You, Vaynah!",
       'IMG_7918': "Thank You, Vaynah!", 'IMG_7894': "We Love You So Much, Vaynah! Thank You!", 'IMG_7924': "Thank You, Vaynah!",
       'IMG_7916': "Thank You, Vaynah!", 'IMG_7919': "God Bless You!", 'IMG_7921': "We Love You So Much, Vaynah!",
       'IMG_7879': "Thank You, Vaynah!", 'IMG_7912': "Thank You, Vaynah!", 'IMG_7901': "God Bless You!", 'IMG_7893': "God Bless You, Vaynah!",
       'IMG_7904': "Thank You, Vaynah!", 'IMG_7930': "Thank You!", 'IMG_7911': "Thank You, Vaynah!"}
def words(t0, t1, text, key=None, reveal=0.55):
    ws = text.split(); tot = sum(len(w) for w in ws) or 1; span = min((t1 - t0) * reveal, 0.11 * len(ws) + 0.3)
    out = []; c = 0
    for w in ws:
        out.append(dict(w=w, t=round(t0 + 0.04 + span * c / tot, 3), k=(key is not None and w == key))); c += len(w)
    return out
lines = []
for k, segs in VO.items():
    for a, b, txt, key in segs:
        t0 = VO_AT[k] + a; t1 = VO_AT[k] + b
        lines.append(dict(t0=round(t0, 3), t1=round(t1 + 0.35, 3), style='vo', words=words(t0, t1, txt, key)))
for a, b, txt in TAS:
    t0 = TAS_AT + a - TAS_A; t1 = TAS_AT + b - TAS_A
    lines.append(dict(t0=round(t0, 3), t1=round(t1 + 0.25, 3), style='calm', words=words(t0, t1, txt)))
for d in S:
    if d['clip'] in THX and d.get('label', '').startswith('THANKS'):
        t0 = d['start'] + 0.12; t1 = d['start'] + d['dur'] - 0.10
        lines.append(dict(t0=round(t0, 3), t1=round(t1, 3), style='calm', words=words(t0, t1, THX[d['clip']], reveal=0.35)))
lines.sort(key=lambda L: L['t0'])
for a, b in zip(lines, lines[1:]):        # never two captions at once
    if a['t1'] > b['t0'] - 0.05: a['t1'] = round(b['t0'] - 0.05, 3)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'captions.json')
json.dump(dict(endt=END, lines=lines), open(out, 'w'), indent=1)
print(out, len(lines), 'lines')
