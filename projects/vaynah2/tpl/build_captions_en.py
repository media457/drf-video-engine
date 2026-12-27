# build_captions_en.py: English captions (Every Word Capitalised) synced to the Norwegian speech.
# Each caption line is timed to the Norwegian phrase it translates (speech segments measured from the VO/interview
# audio); words reveal in quick succession at the line start; one keyword per line gets the green capsule.
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'eng'))
from timeline import VO_AT, INTERVIEW_AT, S
# (VO line, [(start, end, "Caption text", keyword or None), ...]) times are seconds inside each VO file
VO = {
 1: [(0.04, 1.96, "Here, Winter Does Not Come As A Guest …", "Winter"),
     (2.44, 3.86, "It Moves Into The Tents,", "Tents,"),
     (4.18, 6.16, "And Knocks On The Hearts Of The Little Ones.", "Hearts")],
 2: [(0.08, 2.38, "Little Feet Grown Used To The Cold.", "Cold."),
     (2.94, 5.22, "Little Bodies Waiting For A Little Warmth.", "Warmth."),
     (6.08, 7.22, "They Did Not Ask For Much:", None),
     (7.72, 9.85, "Clothes To Shield Them From The Night,", "Night,"),
     (9.85, 12.30, "And Shoes To Carry Them To The Morning.", "Morning.")],
 3: [(0.10, 1.54, "From Hearts In Norway …", "Norway"),
     (1.88, 4.18, "Far Away, Yet Close To The Pain …", "Pain"),
     (4.46, 5.28, "Came The Warmth.", "Warmth.")],
 4: [(0.08, 2.34, "Piece By Piece, Chosen With Care …", "Care"),
     (2.92, 4.25, "For Behind Every Size", None),
     (4.25, 5.84, "Stands A Child Who Is Waiting.", "Child")],
 5: [(0.10, 2.10, "Hands That Know No Fatigue,", "Hands"),
     (2.58, 4.70, "For The Cold Knows No Mercy.", "Mercy."),
     (5.64, 8.02, "Soon The Warehouse Was Filled With Warmth …", "Warmth"),
     (8.32, 9.66, "Ready To Meet The Little Ones.", None)],
 6: [(0.08, 1.86, "Then Came The Day They Had Waited For.", "Day"),
     (2.58, 3.72, "It Was Not Just Clothes.", None),
     (4.48, 6.44, "It Was Warmth They Could Wear,", "Warmth"),
     (6.86, 8.92, "Dignity Preserved,", "Dignity"),
     (9.34, 11.35, "And Joy That Reached Their Faces", "Joy"),
     (11.35, 13.10, "Before The Warmth Reached Their Bodies.", None)],
 7: [(0.08, 1.64, "This Is What The Difference Looks Like …", "Difference"),
     (2.00, 3.56, "When Warmth Arrives In Time.", "Time.")],
 8: [(0.12, 2.44, "From Norway To The Little Ones Of Gaza …", "Gaza"),
     (2.94, 4.30, "Thank You To Every Hand", "Thank"),
     (4.30, 6.02, "That Made This Warmth Possible.", "Warmth")],
}
# interview: her Norwegian, subtitled in English (calm style, no capsule)
IV = [(0.06, 2.68, "People Everywhere Love The Winter."),
      (3.30, 6.48, "But In Gaza, After The War, With Families In Tents,"),
      (6.96, 8.00, "We Don't."),
      (8.56, 11.18, "Because Winter Brings Suffering And Death."),
      (11.66, 15.60, "But Now, Through Vaynah Norway, We Don't Forget Our Children."),
      (16.44, 18.22, "We Reach Out A Helping Hand"),
      (18.62, 21.94, "To Give Warmth To Our Children In Gaza,"),
      (22.30, 25.10, "Through Our Winter Clothing Project:"),
      (25.10, 28.16, "85 Children, 85 Sets Of Winter Clothes."),
      (28.60, 30.92, "This Is Not Just A Charity Project,"),
      (31.86, 34.22, "It Is A Message Of Solidarity And Peace.")]

if os.environ.get('VLANG') == 'en':   # English VO + her original English interview: timings from the English audio
    VO = {
     1: [(0.08, 2.72, "Here, Winter Doesn't Come As A Guest …", "Winter"),
         (3.20, 4.76, "It Moves Into The Tents,", "Tents,"),
         (5.17, 7.52, "And Knocks On The Hearts Of The Little Ones.", "Hearts")],
     2: [(0.02, 2.65, "Small Feet That Have Grown Used To The Cold.", "Cold."),
         (3.25, 5.66, "Small Bodies Waiting For A Little Warmth.", "Warmth."),
         (6.44, 7.69, "They Didn't Ask For Much:", None),
         (8.19, 10.27, "Clothes To Shield Them From The Night,", "Night,"),
         (10.75, 12.96, "And Shoes To Carry Them To The Morning.", "Morning.")],
     3: [(0.09, 1.36, "From Hearts In Norway …", "Norway"),
         (2.10, 4.77, "Far From This Place, Yet Close To The Pain …", "Pain"),
         (5.44, 6.39, "Came The Warmth.", "Warmth.")],
     4: [(0.06, 2.56, "Piece By Piece, Chosen With Care …", "Care"),
         (3.24, 5.05, "Because Behind Every Size,", None),
         (5.36, 6.83, "A Child Is Waiting.", "Child")],
     5: [(0.07, 1.90, "Hands That Know No Fatigue,", "Hands"),
         (2.23, 4.47, "Because The Cold Knows No Mercy.", "Mercy."),
         (5.23, 7.88, "Soon The Whole Warehouse Was Filled With Warmth …", "Warmth"),
         (8.44, 10.20, "Ready To Meet The Little Ones.", None)],
     6: [(0.05, 2.19, "Then Came The Day They Had Waited For.", "Day"),
         (2.85, 4.26, "It Wasn't Just Clothes.", None),
         (4.73, 6.68, "It Was Warmth They Could Wear,", "Warmth"),
         (7.05, 8.50, "Dignity Preserved,", "Dignity"),
         (8.81, 10.95, "And Joy That Reached Their Faces", "Joy"),
         (10.95, 13.14, "Before The Warmth Reached Their Bodies.", None)],
     7: [(0.07, 1.97, "This Is What The Difference Looks Like …", "Difference"),
         (2.58, 4.69, "When Warmth Arrives In Time.", "Time.")],
     8: [(0.09, 2.43, "From Norway To The Little Ones Of Gaza …", "Gaza"),
         (3.01, 4.50, "Thank You To Every Hand", "Thank"),
         (4.50, 6.32, "That Made This Warmth Possible.", "Warmth")],
    }
    IV = [(0.39, 3.14, "People Everywhere In The World Love The Winter Season."),
          (3.69, 5.47, "But In Gaza, After The War,"),
          (5.86, 8.92, "With The Displaced Living In Tents, We Don't Like It."),
          (9.54, 14.11, "Because Winter Brings Suffering And Death."),
          (14.76, 18.58, "But In This Moment, Through Vaynah Norway, We Don't Forget Our Children."),
          (19.30, 21.96, "We Reach Out With Goodness To Give Warmth"),
          (22.50, 24.78, "To Our Children In Gaza,"),
          (25.38, 28.00, "Through Our Winter Clothes Project:"),
          (28.68, 31.70, "85 People, 85 Winter Outfits."),
          (32.51, 35.40, "This Project Is Not Just A Charitable Project,"),
          (35.79, 37.87, "It Is A Message Of Solidarity And Peace.")]
THX = {'T4': ("I'm So Happy!", "Happy!")}
lines = []
def words(text, kw, t0, t1, calm=False):
    ws = text.split()
    span = min(0.11 * len(ws), 0.42 * (t1 - t0), 1.1)          # quick reveal across the line, finished early
    out = []
    for i, w in enumerate(ws):
        out.append(dict(w=w, t=round(t0 + span * i / max(len(ws) - 1, 1), 3), k=(w == kw)))
    return out
for k, segs in VO.items():
    at = VO_AT[k]
    for a, b, txt, kw in segs:
        lines.append(dict(t0=round(at + a - 0.08, 3), t1=round(at + b + 0.25, 3), style='vo', words=words(txt, kw, at + a - 0.04, at + b)))
for a, b, txt in IV:
    lines.append(dict(t0=round(INTERVIEW_AT + a - 0.08, 3), t1=round(INTERVIEW_AT + b + 0.2, 3), style='calm', words=words(txt, None, INTERVIEW_AT + a - 0.04, INTERVIEW_AT + b)))
for d in S:
    if d['clip'].startswith('T') and len(d['clip']) == 2:
        txt, kw = THX.get(d['clip'], ("Thank You, Vaynah!", "Vaynah!"))
        lines.append(dict(t0=round(d['start'] + 0.05, 3), t1=round(d['start'] + d['dur'] - 0.15, 3), style='tag', words=words(txt, kw, d['start'] + 0.08, d['start'] + d['dur'] * 0.6)))
lines.sort(key=lambda L: L['t0'])
# a kid's tag never steps on the end of a voice line: it waits until that line has been read
for i in range(1, len(lines)):
    L, P = lines[i], lines[i - 1]
    if L['style'] == 'tag' and P['style'] != 'tag' and P['t1'] > L['t0'] - 0.45:
        sh = P['t1'] + 0.40 - L['t0']
        L['t0'] = round(L['t0'] + sh, 3)
        for w in L['words']: w['t'] = round(w['t'] + sh, 3)
# a line leaves when the next one is about to arrive
for i in range(len(lines) - 1):
    if lines[i + 1]['t0'] - lines[i]['t1'] < 0.6: lines[i]['t1'] = round(lines[i + 1]['t0'] - 0.38, 3)
end_card = [d for d in S if d['clip'] == 'ENDCARD'][0]['start']
json.dump(dict(endt=end_card, lines=lines), open(os.path.join(os.path.dirname(__file__), 'captions_envo.json' if os.environ.get('VLANG') == 'en' else 'captions_en.json'), 'w'), ensure_ascii=False, indent=1)
print(len(lines), 'lines; end card at', end_card)
for L in lines: print(L['t0'], L['t1'], L['style'], ' '.join(w['w'] + ('*' if w['k'] else '') for w in L['words']))
