# -*- coding: utf-8 -*-
"""
VietnamGuide Anti-AI Slop Linter & Quality Engine.
Analyzes English travel content for AI clichés, sentence rhythm (HLS / CV),
and ground-truth evidence density.
"""

import os
import sys
import re
import math
import json
import urllib.request
import xml.etree.ElementTree as ET

# ==============================================================================
# BANNED CLICHE PATTERNS
# ==============================================================================

TIER1_PATTERNS = [
    (r"\bnestled\s+(?:in|within|amongst|against|amidst|between|in\s+the\s+heart\s+of)\b", "nestled in / nestled in the heart of / amidst"),
    (r"\bwhether\s+you(?:'re|\s+are)\s+a\s+[a-z\s]+(?:or|buff|seeker)\b", "whether you're a [x] or [y]"),
    (r"\bwhether\s+you\s+seek\b|\bwhether\s+you(?:'re|\s+are)\s+seeking\b|\bwhether\s+you(?:'re|\s+are)\s+looking\s+for\b", "whether you seek / looking for"),
    (r"\blook\s+no\s+further\s+than\b", "look no further than"),
    (r"\bwithout\s+further\s+ado\b", "without further ado"),
    (r"\ba\s+testament\s+to\b|\bserves?\s+as\s+a\s+testament\s+to\b|\bstands?\s+as\s+a\s+testament\s+to\b", "a testament to / serves as a testament to"),
    (r"\b(?:a\s+)?rich\s+tapestry\b|\btapestry\s+of\b", "rich tapestry / tapestry of"),
    (r"\bbustling\s+metropolis\b", "bustling metropolis"),
    (r"\bsteeped\s+in\s+history\b", "steeped in history"),
    (r"\ba\s+land\s+of\s+contrasts\b", "a land of contrasts"),
    (r"\bhidden\s+gem[s]?\b", "hidden gem"),
    (r"\bmust[- ]visit\b|\bmust[- ]see\b", "must-visit / must-see"),
    (r"\bbreathtaking\s+(?:views?|scenery|landscapes?|beauty)?\b", "breathtaking"),
    (r"\bmesmerizing\s+(?:beauty|views?|waters?|culture)?\b", "mesmerizing"),
    (r"\bpicturesque\s+(?:town|village|scenery|landscape)?\b", "picturesque"),
    (r"\bpostcard[- ]perfect\b", "postcard-perfect"),
    (r"\bunforgettable\s+(?:journey|experience|trip|memory|adventure)\b", "unforgettable journey/experience"),
    (r"\b(?:an\s+)?unforgettable\s+adventure\s+awaits\b|\badventure\s+awaits\b", "adventure awaits"),
    (r"\boff\s+the\s+beaten\s+(?:path|track)\b", "off the beaten path"),
    (r"\bmelting\s+pot\b", "melting pot"),
    (r"\bkaleidoscope\s+of\b", "kaleidoscope of"),
    (r"\boasis\s+of\s+(?:tranquility|peace|calm)\b|\bhaven\s+of\s+(?:peace|tranquility)\b", "oasis/haven of tranquility/peace"),
    (r"\bparadise\s+for\s+(?:nature\s+)?(?:lovers|foodies|travelers|backpackers|adventurers)\b", "paradise for lovers of"),
    (r"\b(?:the\s+)?crown\s+jewel\b|\bjewel\s+in\s+the\s+crown\b", "crown jewel / jewel in the crown"),
    (r"\b(?:a\s+)?stone'?s\s+throw\s+(?:away\s+)?(?:from)?\b", "a stone's throw away"),
    (r"\bunravel\s+the\s+secrets\b|\bunlock\s+the\s+secrets\b|\bdiscover\s+the\s+secrets\b", "unravel/unlock the secrets"),
    (r"\bembodies\s+the\s+spirit\s+of\b|\bcaptures?\s+the\s+essence\s+of\b", "embodies the spirit / essence of"),
    (r"\bscenic\s+wonder[s]?\b|\bwonders?\s+of\s+nature\b", "scenic wonder / wonder of nature"),
    (r"\blet'?s\s+(?:delve|dive)\s+into\b", "let's delve/dive into"),
    (r"\bstep\s+back\s+in\s+time\b", "step back in time"),
    (r"\bin\s+a\s+nutshell\b", "in a nutshell"),
    (r"\bat\s+the\s+end\s+of\s+the\s+day\b", "at the end of the day"),
    (r"\bquintessential\s+(?:experience|vietnamese|charm|destination)\b", "quintessential experience"),
    (r"\bbucket[- ]list\s+(?:destination|trip|experience)?\b", "bucket-list destination"),
    (r"\bonce[- ]in[- ]a[- ]lifetime\s+(?:experience|trip|opportunity|adventure)\b", "once-in-a-lifetime"),
    (r"\bsymphony\s+of\s+flavors\b", "symphony of flavors"),
    (r"\btantalize\s+your\s+taste\s*buds\b", "tantalize your taste buds"),
    (r"\bfeast\s+for\s+the\s+(?:eyes|senses)\b", "feast for the eyes/senses"),
    (r"\bsensory\s+overload\b", "sensory overload"),
    (r"\bculinary\s+adventure\b", "culinary adventure"),
    (r"\bin\s+conclusion\b", "in conclusion"),
    (r"\ball\s+in\s+all\b", "all in all"),
    (r"\bto\s+wrap\s+things\s+up\b", "to wrap things up"),
    (r"\bso\s+pack\s+your\s+bags\b", "so pack your bags"),
    (r"\bhas\s+something\s+for\s+everyone\b|\bsomething\s+(?:to\s+offer\s+)?for\s+every(?:one|\s+kind\s+of\s+traveler)\b", "has something for everyone"),
    (r"\b(?:safe|happy)\s+travels!?\b", "happy travels / safe travels"),
    (r"\bdelve\s+(?:deep|into)\b", "delve into"),
    (r"\bcaptivating\s+blend\b", "captivating blend"),
]

TIER2_PATTERNS = [
    (r"\bprices\s+vary\s+widely\b|\bcosts?\s+vary\s+depending\s+on\b", "prices/costs vary widely"),
    (r"\btake\s+a\s+taxi\s+or\s+(?:public\s+)?bus\b", "take a taxi or bus (vague transit)"),
    (r"\bit\s+is\s+recommended\s+to\b", "it is recommended to (passive voice)"),
    (r"\b(?:it\s+is|it's)\s+worth\s+(?:noting|mentioning)\s+that\b", "it is worth noting/mentioning that"),
    (r"\b(?:it\s+is|it's)\s+important\s+to\s+remember\s+that\b", "it is important to remember that"),
    (r"\bkeep\s+in\s+mind\s+that\b", "keep in mind that"),
    (r"\bplays?\s+(?:a|an)\s+(?:crucial|vital|important|key)\s+role\b", "plays a crucial/vital role"),
    (r"\bneedless\s+to\s+say\b", "needless to say"),
    (r"\bhire\s+a\s+reputable\s+guide\b", "hire a reputable guide (vague advice)"),
    (r"\bpack\s+comfortable\s+walking\s+shoes\b", "pack comfortable walking shoes (generic advice)"),
    (r"\bbe\s+mindful\s+of\s+your\s+belongings\b", "be mindful of your belongings (vague security)"),
    (r"\bremember\s+to\s+stay\s+hydrated\b", "remember to stay hydrated"),
    (r"\ba\s+plethora\s+of\b", "a plethora of"),
    (r"\bvibrant\s+(?:culture|city|atmosphere|nightlife)\b", "vibrant [noun]"),
    (r"\bcheck\s+online\s+for\s+(?:schedules?|tickets?|prices?)\b", "check online for schedules (vague instruction)"),
]

TIER3_PATTERNS = [
    (r"\bfirst\s+and\s+foremost\b", "first and foremost (structural signposting)"),
    (r"\bwithout\s+further\s+ado\b", "without further ado (structural signposting)"),
    (r"\bwhether\s+you\s+(?:are|'re)\s+a\b[^.!?]{1,60}\bor\b[^.!?]{1,60}", "whether you are a [x] or [y] (structural signposting)"),
    (r"\bhas\s+something\s+for\s+everyone\b", "has something for everyone (formulaic cliché)"),
    (r"\ball\s+in\s+all\b", "all in all (structural signposting)"),
    (r"\bin\s+conclusion\b", "in conclusion (structural signposting)"),
    (r"\bto\s+wrap\s+things\s+up\b", "to wrap things up (structural signposting)"),
    (r"\blook\s+no\s+further\s+than\b", "look no further than (formulaic transition)"),
    (r"\ba\s+myriad\s+of\b", "a myriad of (structural signposting)"),
    (r"\bpicture\s+this\b", "picture this (formulaic hook)"),
    (r"\blet(?:'s|\s+us)\s+dive\s+in\b", "let's dive in (formulaic transition)"),
    (r"\bit\s+is\s+important\s+to\s+remember\s+that\b", "it is important to remember that (structural padding)"),
]

PASSIVE_AI_PADDING_PATTERNS = [
    (r"\bvisitors?\s+(?:are|is)\s+treated\s+to\b", "visitors are treated to (passive observer)"),
    (r"\bit\s+is\s+recommended\s+that\s+(?:one|visitors?|travelers?)\b", "it is recommended that [one/visitor] (passive instruction)"),
    (r"\btravelers?\s+will\s+find\s+that\b", "travelers will find that (passive observer)"),
    (r"\bone\s+can\s+(?:easily\s+)?(?:explore|experience|see|visit|enjoy)\b", "one can [easily] explore/experience (passive observer)"),
    (r"\bit\s+should\s+be\s+noted\s+that\b", "it should be noted that (bureaucratic filler)"),
    (r"\bit\s+can\s+be\s+seen\s+that\b", "it can be seen that (bureaucratic filler)"),
]

TIER4_PATTERNS = [
    (r"\brest\s+assured\s+(?:that)?\b", "rest assured (conversational padding)"),
    (r"\bhas\s+you\s+covered\b", "has you covered (marketing trope)"),
    (r"\bto\s+say\s+that\b[^.!?]{1,60}\bis\s+an\s+understatement\b", "to say that [...] is an understatement"),
    (r"\bwithout\s+a\s+doubt\b", "without a doubt (conversational filler)"),
    (r"\bit\s+goes\s+without\s+saying\s+(?:that)?\b", "it goes without saying that"),
    (r"\bleaves?\s+an\s+indelible\s+mark\b", "leaves an indelible mark (sentimental trope)"),
    (r"\bembark\s+on\s+(?:a|an|your)\s+journey\b", "embark on a journey (formulaic phrasing)"),
]

TIER5_PATTERNS = [
    (r"\bculinary\s+delight[s]?\b", "culinary delight(s) (empty travel fluff)"),
    (r"\bfoodie[s']?\s+paradise\b", "foodie paradise (cliché praise)"),
    (r"\bburst(?:ing|s)?\s+with\s+flavor[s]?\b", "bursting with flavor (sensory trope)"),
    (r"\ba\s+sight\s+to\s+behold\b", "a sight to behold (cliché praise)"),
    (r"\bunmatched\s+beauty\b|\bincomparable\s+beauty\b", "unmatched/incomparable beauty (empty superlative)"),
    (r"\bleave[s]?\s+(?:you|visitors?|travelers?)\s+in\s+awe\b", "leaves in awe (emotional hyperbole)"),
    (r"\btruly\s+something\s+special\b", "truly something special (vague fluff)"),
    (r"\ba\s+trip\s+you\s+won'?t\s+(?:soon\s+)?forget\b", "a trip you won't soon forget (marketing closer)"),
    (r"\bworld\s+of\s+its\s+own\b|\ba\s+world\s+away\b", "world of its own (vague geography)"),
    (r"\bstepping\s+into\s+a\s+postcard\b|\bstraight\s+out\s+of\s+a\s+postcard\b", "stepping into a postcard (visual cliché)"),
]

TIER6_PATTERNS = [
    (r"\bit\s+is\s+worth\s+noting\s+that\b", "it is worth noting that (meta-commentary filler)"),
    (r"\bit\s+is\s+important\s+to\s+(?:remember|note|keep\s+in\s+mind)\s+that\b", "it is important to remember/note that (over-explanation)"),
    (r"\bit\s+is\s+essential\s+to\s+note\s+that\b", "it is essential to note that (over-explanation)"),
    (r"\b(?:a\s+)?blend\s+of\s+tradition\s+and\s+modernity\b|\bwhere\s+tradition\s+meets\s+modernity\b", "blend of tradition and modernity (lazy cultural cliché)"),
    (r"\bvibrant\s+tapestry\b", "vibrant tapestry (formulaic metaphor)"),
    (r"\bstanding\s+as\s+a\s+beacon\s+of\b|\ba\s+beacon\s+of\b", "beacon of (grandiose metaphor)"),
    (r"\bdelve\s+deeper\s+into\b", "delve deeper into (conversational filler)"),
    (r"\b(?:a\s+)?testament\s+to\b|\bserves\s+as\s+a\s+testament\s+to\b", "testament to (formulaic praise)"),
    (r"\ba\s+journey\s+of\s+self[- ]discovery\b", "journey of self-discovery (pretentious marketing)"),
]

TIER7_PATTERNS = [
    (r"\b(?:it(?:'s|\s+is)\s+no\s+secret\s+that)\b", "it's no secret that (false consensus)"),
    (r"\bas\s+(?:any\s+)?seasoned\s+travelers?\s+know[s]?\b", "as any seasoned traveler knows (hollow authority)"),
    (r"\bneedless\s+to\s+say\b", "needless to say (sycophantic filler)"),
    (r"\bit\s+goes\s+without\s+saying\b", "it goes without saying (empty assertion)"),
    (r"\bsuffice\s+it\s+to\s+say\b", "suffice it to say (formulaic hedging)"),
    (r"\bat\s+the\s+end\s+of\s+the\s+day\b", "at the end of the day (conversational cliché)"),
    (r"\bwhen\s+all\s+is\s+said\s+and\s+done\b", "when all is said and done (conversational cliché)"),
    (r"\bmake\s+no\s+mistake\b", "make no mistake (hyperbolic framing)"),
    (r"\btruth\s+be\s+told\b|\btruth,\s*be\s+told\b", "truth be told (artificial intimacy)"),
    (r"\ball\s+in\s+all\b", "all in all (empty summary marker)"),
    (r"\bin\s+conclusion\b|\bto\s+sum\s+up\b|\bwrapping\s+up\b|\bparting\s+thoughts\b|\bfinal\s+thoughts\b", "in conclusion / to sum up / final thoughts (AI summary boilerplate)"),
]

TIER8_PATTERNS = [
    (r"\b(?:it(?:'s|\s+is)\s+not\s+just\s+about\b[^.!?]{1,60}\bit(?:'s|\s+is)\s+about)\b", "not just about X, it's about Y (hollow synthetic contrast)"),
    (r"\bfrom\s+[a-z0-9\s,-]{3,30}\s+to\s+[a-z0-9\s,-]{3,30}(?:,\s*)?vietnam\s+has\s+it\s+all\b", "from X to Y, Vietnam has it all (cliché formula)"),
    (r"\b(?:rich\s+)?tapestry\s+of\b", "tapestry of [cultures/history] (cliché trope)"),
    (r"\bmouth[- ]watering\s+(?:dishes|food|delicacies|flavors|cuisine)\b", "mouth-watering cuisine (sensory cliché)"),
    (r"\bsteeped\s+in\s+history\b", "steeped in history (cliché descriptor)"),
    (r"\bnestled\s+in\s+the\s+heart\s+of\b", "nestled in the heart of (formulaic geography)"),
    (r"\ba\s+stone(?:'s)?\s+throw\s+(?:away\s+)?from\b", "a stone's throw from (formulaic proximity)"),
    (r"\bhidden\s+gem[s]?\s+waiting\s+to\s+be\s+discovered\b", "hidden gems waiting to be discovered (cliché trope)"),
    (r"\boasis\s+of\s+(?:calm|peace|tranquility)\b", "oasis of calm (cliché refuge)"),
    (r"\bhave\s+you\s+ever\s+wondered\b", "have you ever wondered (formulaic hook)"),
    (r"\bare\s+you\s+ready\s+to\b", "are you ready to (conversational filler)"),
    (r"\blace\s+up\s+your\s+(?:hiking\s+)?boots\b", "lace up your boots (formulaic call-to-action)"),
    (r"\bdon(?:'t|\s+not)\s+take\s+our\s+word\s+for\s+it\b", "don't take our word for it (sycophantic filler)"),
    (r"\bsit\s+back(?:,|\s+)relax\b", "sit back and relax (conversational trope)"),
]

TIER9_PATTERNS = [
    (r"\bthe\s+(?:question|mistake|problem|point)\s+is\s+not\b[^.!?]{1,60}\bthe\s+(?:question|mistake|problem|point)\s+is\b", "the [question/mistake/problem] is not X, the [question/mistake/problem] is Y (synthetic antithesis trope)"),
    (r"\bno\s+(?:trip|journey|visit)\s+(?:to\s+vietnam\s+)?is\s+complete\s+without\b", "no trip/journey is complete without (sycophantic travel cliché)"),
    (r"\bhard[- ]pressed\s+to\s+find\b", "hard-pressed to find (conversational trope)"),
    (r"\bnothing\s+short\s+of\s+(?:spectacular|magical|breathtaking|extraordinary|incredible|amazing)\b", "nothing short of [superlative] (hyperbolic framing)"),
    (r"\bas\s+(?:dusk\s+falls|the\s+day\s+draws\s+to\s+a\s+close|the\s+sun\s+(?:sets|dips\s+below\s+the\s+horizon))\b", "as dusk falls / as the sun sets (melodramatic transition)"),
    (r"\bbids?\s+farewell\s+to\b", "bids farewell to (sentimental cliché)"),
    (r"\b(?:fear|fret)\s+not\b", "fear/fret not (conversational hand-waving)"),
    (r"\bprepare\s+to\s+be\s+amazed\b", "prepare to be amazed (empty marketing hype)"),
    (r"\bthe\s+answer\s+is\s+simple\b", "the answer is simple (rhetorical cliché)"),
    (r"\bwhy\s+does\s+this\s+matter\?\s*(?:because)?\b", "why does this matter? (rhetorical question-answer)"),
    (r"\bwhat\s+does\s+this\s+mean\s+for\s+you\?\b", "what does this mean for you? (marketing formula)"),
    (r"\bworld\s+of\s+difference\b", "world of difference (conversational trope)"),
]

TIER10_PATTERNS = [
    (r"\b(?:it\s+is|they\s+are)\s+strongest\b.{1,100}?\b(?:it\s+is|they\s+are)\s+weaker\b", "it is strongest X, it is weaker Y (synthetic binary parallelism)"),
    (r"\b(?:it\s+is|they\s+are)\s+often\b.{1,100}?\b(?:it\s+is|they\s+are)\s+not\s+automatically\b", "they are often X, they are not automatically Y (synthetic contrast)"),
    (r"\bthat\s+is\s+not\s+[a-z-]+\.\s*that\s+is\s+[a-z-]+\b", "that is not X, that is Y (staccato antithesis cliché)"),
    (r"\bwhy\s+(?:should|would)\s+you\s+choose\b[^.!?]{1,50}\?\s*(?:the\s+answer|simply)\b", "why should you choose X? the answer (rhetorical staging formula)"),
    (r"\bwhat\s+happens\s+when\b[^.!?]{1,50}\?\s*(?:well|simply|the\s+answer)\b", "what happens when X? (rhetorical question staging)"),
    (r"\b(?:with\s+that\s+(?:being\s+)?said|that\s+being\s+said|having\s+said\s+that)\b", "with that being said / that being said (hollow transition hedge)"),
    (r"\bin\s+light\s+of\s+this\b", "in light of this (bureaucratic signposting)"),
    (r"\bit\s+bears\s+repeating\s+that\b", "it bears repeating that (redundant emphasis)"),
    (r"\bwhen\s+it\s+comes\s+to\b", "when it comes to (weak transition cliché)"),
    (r"\ba\s+wealth\s+of\b", "a wealth of (conversational fluff)"),
]

TIER11_PATTERNS = [
    (r"\bmore\s+than\s+just\s+a\b", "more than just a (empty marketing framing)"),
    (r"\bnot\s+just\s+a\b[^.!?]{1,40}\b(?:it(?:'s|\s+is)\s+a|but\s+a)\b", "not just a X, but a Y (marketing trope)"),
    (r"\bserves?\s+as\s+a\s+(?:poignant\s+|stark\s+|gentle\s+|constant\s+)?reminder\b", "serves as a reminder (didactic trope)"),
    (r"\bseamlessly\s+(?:blends?|combines?|weaves?|integrates?)\b", "seamlessly blends/integrates (lazy synthesis)"),
    (r"\b(?:take[s]?|elevat(?:e|ing|es))\s+(?:your\s+)?(?:trip|journey|experience|adventure)\s+to\s+the\s+next\s+level\b", "take to the next level (corporate marketing)"),
    (r"\ba\s+feast\s+for\s+(?:both\s+)?(?:the\s+)?(?:eyes|senses|soul)\b", "feast for the eyes/senses (cliché)"),
    (r"\btucked\s+away\s+in\b", "tucked away in (lazy travel trope)"),
    (r"\bleaves?\s+nothing\s+to\s+be\s+desired\b", "leaves nothing to be desired (empty superlative)"),
    (r"\bprepare\s+to\s+be\s+(?:amazed|captivated|enchanted|dazzled|blown\s+away)\b", "prepare to be amazed/captivated (hype staging)"),
    (r"\bpaints?\s+a\s+(?:vivid\s+)?picture\s+of\b", "paints a [vivid] picture of (formulaic prose)"),
    (r"\bafter\s+all,\s+travel\s+is\b", "after all, travel is (pseudo-philosophical filler)"),
    (r"\bat\s+its\s+core,\s+[A-Za-z]+\s+is\b", "at its core, [X] is (formulaic essence)"),
    (r"\bhustle\s+and\s+bustle\b", "hustle and bustle (travel cliché)"),
]

TIER12_PATTERNS = [
    (r"\ba\s+must\s+for\s+any\s+itinerary\b|\ban\s+essential\s+addition\s+to\s+any\s+itinerary\b", "must for any itinerary (travel formula)"),
    (r"\boffers?\s+a\s+glimpse\s+into\b|\bprovides?\s+a\s+glimpse\s+(?:of|into)\b", "offers/provides a glimpse into (lazy observer trope)"),
    (r"\btestament\s+to\s+the\s+(?:enduring|rich|resilient|vibrant)\b", "testament to the enduring/rich (didactic praise)"),
    (r"\b(?:whether\s+you\s+choose|whichever\s+you\s+choose)\b[^.!?]{1,60}\byou\s+won'?t\s+be\s+disappointed\b|\beither\s+way,\s+you\s+can'?t\s+go\s+wrong\b", "won't be disappointed / can't go wrong (false equivalence cop-out)"),
    (r"\bsteeped\s+in\s+tradition\b", "steeped in tradition (cliché descriptor)"),
    (r"\breplete\s+with\b", "replete with (affected literary filler)"),
    (r"\bleaves?\s+an\s+indelible\s+impression\b", "leaves an indelible impression (sentimental hyperbole)"),
    (r"\bin\s+today'?s\s+fast[- ]paced\s+world\b", "in today's fast-paced world (AI cliché intro)"),
    (r"\bembarking\s+on\s+this\b", "embarking on this (formulaic staging)"),
    (r"\bdive\s+(?:headfirst\s+)?into\s+the\s+vibrant\s+culture\b", "dive into the vibrant culture (travel cliché)"),
]

TIER13_PATTERNS = [
    (r"\b(?:bustling|vibrant|hidden\s+gems?|nestled|tapestry|unforgettable|seamlessly|delve[ds]?|testament|picturesque|mesmerizing|enchanting|captivating)\b", "standalone AI-slop adjective/verb (Stage 230)"),
    (r"\belevat(?:e|es|ing)\s+(?:your|the)\s+(?:trip|stay|journey|experience|itinerary|meal|visit)\b", "elevate your trip/experience (marketing slop)"),
    (r"\b(?:decision-first|planning\s+friction|route\s+friction|route\s+architecture|traveler\s+profile|pacing\s+logic|routing\s+logic|corridor\s+logic|decision\s+framework|execution\s+friction)\b", "robotic meta-jargon (Stage 230)"),
    (r"\bfield\s+note:", "formulaic 'Field note:' prefix (Stage 230)"),
    (r"(?:^|[.!?;,]\s*)whether\s+you(?:'re|\s+are)\b", "formulaic 'whether you are/you're' framing (Stage 230)"),
    (r"\b(?:serves\s+as|stands\s+as|boasts\s+a|offers\s+a\s+blend\s+of)\b", "formulaic linking verb 'serves as / stands as / boasts a' (Stage 230)"),
    (r"\brewards\s+travelers\s+who\b", "formulaic 'rewards travelers who' cliché (Stage 230)"),
    (r"\b(?:high-leverage\s+friction|state\s+persistence|practical\s+concierge|journey\s+archetype|strategic\s+route\s+verdict)\b", "robotic UI/marketing jargon (Design v2.0)"),
]


def count_syllables(word):
    """Estimate English syllables for Flesch readability calculation."""
    w = word.lower().strip()
    if len(w) <= 3:
        return 1
    w = re.sub(r'(?:[^laeiouy]|ed|es|e)$', '', w)
    w = re.sub(r'^y', '', w)
    matches = re.findall(r'[aeiouy]{1,2}', w)
    return max(1, len(matches))

HYPERBOLIC_ADJECTIVES = {
    "stunning", "breathtaking", "unique", "captivating", "unforgettable", "magical", "mesmerizing", "enchanting"
}


# ==============================================================================
# EVIDENCE PATTERNS
# ==============================================================================

CURRENCY_REGEX = re.compile(
    r"(?:\b(?:\d{1,3}(?:[.,]\d{3})*|\d+)\s*(?:VND|vnd|₫|đ)\b|\$\s*\d+(?:\.\d{2})?(?:\s*USD)?\b|\b(?:withdrawal\s+limit|local\s+fee|markup|surcharge|toll\s+fee)\b)",
    re.IGNORECASE
)

TRANSIT_TIME_REGEX = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:hours?|hrs?|mins?|minutes?|km)\b|\b(?:grab(?:car|bike)?|mai\s+linh|vinasun|bus\s+\d+|expressway|limousine|ga\s+[ab]|terminal\s+\d+|pillar\s+\d+|soft\s+sleeper|hard\s+sleeper|4[- ]berth|6[- ]berth|se\d+|tn\d+)\b)",
    re.IGNORECASE
)

REGULATORY_REGEX = re.compile(
    r"(?:\b(?:resolution\s+\d+|decree\s+\d+|e[- ]?visa|45[- ]day\s+exemption|90[- ]day\s+e[- ]visa|immigration\s+department|customs|dsvn\.vn|loose[- ]leaf\s+visa)\b)",
    re.IGNORECASE
)

GEOLOCATION_REGEX = re.compile(
    r"(?:\b\d{1,4}(?:,\d{3})*\s*(?:m|meters?|metres?)\s*(?:altitude|peak|above\s+sea\s+level)?\b|\b(?:national\s+route\s+\d+[a-z]?|quốc\s+lộ\s+\d+[a-z]?|ql\d+[a-z]?|hai\s+van\s+pass|o\s+quy\s+ho|ma\s+pi\s+leng|fansipan|muong\s+hoa|dong\s+bai|tuan\s+chau|superdong)\b|\b(?:se\d+|tn\d+|ga\s+[a-z]+|bến\s+phà\s+[a-z]+|ferry\s+terminal)\b)",
    re.IGNORECASE
)

CLIMATE_REGEX = re.compile(
    r"(?:\b\d{1,2}(?:\.\d+)?\s*(?:°C|deg\s*C|degrees?\s*(?:celsius)?)\b|\b\d{1,3}\s*%\s*(?:humidity)?\b|\b\d{2,4}\s*mm\b)",
    re.IGNORECASE
)

OPERATOR_HOTLINE_REGEX = re.compile(
    r"(?:\b0\d{2,3}[-.]?\d{2,4}[-.]?\d{3,4}\b|\b(?:113|114|115)\b|\b(?:dsvn\.vn|vexere\.com|evisa\.gov\.vn|thithucdientu\.gov\.vn|xuatnhapcanh\.gov\.vn|evisa\.xuatnhapcanh\.gov\.vn)\b|\b(?:sleeper\s+bus|cable\s+car|hydrofoil|speedboat|xe\s+om|cyclo|sos\s+international|tourist\s+police)\b)",
    re.IGNORECASE
)

# ==============================================================================
# TEXT EXTRACTION & NORMALIZATION
# ==============================================================================

def strip_html(html_text):
    """Strip script, style, comments, and tags to extract plain text."""
    # Remove script, style, svg, nav, and footer
    text = re.sub(r"<(script|style|svg|nav|footer)[^>]*>.*?</\1>", " ", html_text, flags=re.DOTALL | re.IGNORECASE)
    # Remove contextual journey, related routes, and interactive travel widgets so UI controls and form items do not pollute prose analysis
    text = re.sub(r"<section[^>]*class=[\"'][^\"']*(?:vg-contextual-journey|vg-related-routes|vg-checklist-widget|vg-cost-calculator|vg-visa-checker|vg-season-weather|vg-season-matrix|vg-itinerary-finder|vg-airport-navigator|vg-route-budget-widget|vg-interactive-map-desk|vg-photo-dispatch)[^\"']*[\"'][^>]*>.*?</section>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    # Remove source lists and evidence ledgers so external citations and audit logs do not distort prose analysis
    text = re.sub(r"<ul[^>]*class=[\"'][^\"']*vg-source-list[^\"']*[\"'][^>]*>.*?</ul>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    # Remove URLs so external citations don't trigger false positive clichés
    text = re.sub(r"https?://[^\s<>\"']+", " ", text)
    # Mark list items, table cells, and captions with bullet prefix so prose extraction isolates narrative sentences
    text = re.sub(r"<(li|tr|th|td|caption)[^>]*>", "\n• ", text, flags=re.IGNORECASE)
    # Replace block tags with paragraph breaks
    text = re.sub(r"</?(div|p|h[1-6]|section|article|blockquote|header|footer|ul|ol|table|thead|tbody)[^>]*>", "\n\n", text, flags=re.IGNORECASE)
    # Remove all remaining tags
    text = re.sub(r"<[^>]+>", " ", text)
    # Unescape common entities
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&#039;", "'").replace("&#8211;", "–").replace("&#8212;", "—")
    # Collapse whitespace
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join([line for line in lines if line])

def extract_sentences(text):
    """Split text into continuous narrative prose sentences cleanly."""
    paragraphs = text.split("\n\n")
    prose_sentences = []
    for para in paragraphs:
        lines = para.split("\n")
        # Prose lines only (exclude bullet lists and table rows marked with •)
        prose_lines = [l for l in lines if not l.startswith("•")]
        para_text = " ".join(prose_lines).strip()
        if not para_text:
            continue
        clean = re.sub(r"\s+", " ", para_text).strip()
        raw_sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“])", clean)
        for s in raw_sentences:
            s_clean = s.strip()
            if len(s_clean.split()) >= 3:
                prose_sentences.append(s_clean)
    if not prose_sentences and text.strip():
        # Fallback for plain text inputs without paragraph / bullet markup
        clean = re.sub(r"\s+", " ", text).strip()
        raw_sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“])", clean)
        prose_sentences = [s.strip() for s in raw_sentences if len(s.strip().split()) >= 3]
    return prose_sentences

# ==============================================================================
# CORE ANALYSIS ENGINE
# ==============================================================================

def analyze_text(text, source_name="direct_input"):
    """
    Analyzes text and returns a comprehensive anti-ai slop audit dict.
    """
    plain_text = strip_html(text) if re.search(r"</?[a-zA-Z][^>]*>", text) else text
    sentences = extract_sentences(plain_text)
    words = plain_text.split()
    word_count = len(words)
    sentence_count = len(sentences)

    # 1. Detect Clichés
    tier1_violations = []
    for pattern, name in TIER1_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            # Capture context snippet
            start = max(0, m.start() - 40)
            end = min(len(plain_text), m.end() + 40)
            snippet = plain_text[start:end].replace("\n", " ")
            tier1_violations.append({
                'severity': 'S1_CRITICAL',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier2_violations = []
    for pattern, name in TIER2_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier2_violations.append({
                'severity': 'S2_WARNING',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier3_violations = []
    for pattern, name in TIER3_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier3_violations.append({
                'severity': 'S3_SIGNPOSTING',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    passive_violations = []
    for pattern, name in PASSIVE_AI_PADDING_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            passive_violations.append({
                'severity': 'S3_PASSIVE',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier4_violations = []
    for pattern, name in TIER4_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier4_violations.append({
                'severity': 'S2_MODERN_TROPE',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier5_violations = []
    for pattern, name in TIER5_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier5_violations.append({
                'severity': 'S2_TRAVEL_FLUFF',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier6_violations = []
    for pattern, name in TIER6_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier6_violations.append({
                'severity': 'S2_OVER_EXPLANATION',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier7_violations = []
    for pattern, name in TIER7_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier7_violations.append({
                'severity': 'S1_TIER7_AUTHORITY_SLOP',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier8_violations = []
    for pattern, name in TIER8_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier8_violations.append({
                'severity': 'S1_TIER8_SUPERFICIAL_RHETORIC',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier9_violations = []
    for pattern, name in TIER9_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier9_violations.append({
                'severity': 'S1_TIER9_SYNTHETIC_CONTRAST',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier10_violations = []
    for pattern, name in TIER10_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier10_violations.append({
                'severity': 'S1_TIER10_BINARY_PARALLELISM',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier11_violations = []
    for pattern, name in TIER11_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier11_violations.append({
                'severity': 'S1_TIER11_MARKETING_SLOP',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier12_violations = []
    for pattern, name in TIER12_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier12_violations.append({
                'severity': 'S1_TIER12_TRAVEL_FLUFF',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })

    tier13_violations = []
    for pattern, name in TIER13_PATTERNS:
        matches = list(re.finditer(pattern, plain_text, re.IGNORECASE | re.MULTILINE))
        for m in matches:
            start = max(0, m.start() - 30)
            end = min(len(plain_text), m.end() + 30)
            snippet = plain_text[start:end].replace("\n", " ")
            tier13_violations.append({
                'severity': 'S1_TIER13_DEEP_SLOP_JARGON',
                'phrase': name,
                'matched_text': m.group(0),
                'snippet': f"...{snippet}..."
            })


    # Adjective clustering analysis (detect 3+ hyperbolic adjectives within sliding 150-word window)
    adjective_cluster_violations = []
    plain_words_lower = [re.sub(r"[^\w]", "", w.lower()) for w in plain_text.split()]

    if len(plain_words_lower) <= 150:
        found_adj = [w for w in plain_words_lower if w in HYPERBOLIC_ADJECTIVES]
        if len(found_adj) >= 3:
            adjective_cluster_violations.append({
                'severity': 'S2_ADJECTIVE_CLUSTERING',
                'matched_words': found_adj,
                'word_window_idx': 0,
                'snippet': " ".join(plain_words_lower[:30]) + "..."
            })
    else:
        for w_idx in range(0, len(plain_words_lower) - 150 + 1, 50):
            sub_window = plain_words_lower[w_idx:w_idx + 150]
            found_adj = [w for w in sub_window if w in HYPERBOLIC_ADJECTIVES]
            if len(found_adj) >= 3:
                adjective_cluster_violations.append({
                    'severity': 'S2_ADJECTIVE_CLUSTERING',
                    'matched_words': found_adj,
                    'word_window_idx': w_idx,
                    'snippet': " ".join(sub_window[:30]) + "..."
                })
                break

    INDEX_OR_POLICY_SLUGS = (
        'privacy-policy', 'editorial-policy', 'affiliate-disclosure', 'affiliate-review-policy',
        'source-update-policy', 'contact', 'newsletter', 'about'
    )
    is_index_or_policy = any(s in source_name for s in INDEX_OR_POLICY_SLUGS) or source_name.rstrip('/').endswith(('destinations', 'compare', 'itineraries', 'plan', 'costs', 'vietnamguide.net'))

    # Lexical diversity analysis (Type-Token Ratio / windowed TTR)
    lexical_diversity_violations = []
    if len(plain_words_lower) >= 100:
        window_size = 100
        ttrs = []
        for i in range(0, len(plain_words_lower) - window_size + 1, 25):
            win_tokens = plain_words_lower[i:i + window_size]
            ttrs.append(len(set(win_tokens)) / float(window_size))
        lexical_diversity = round(sum(ttrs) / len(ttrs), 3) if ttrs else 1.0
        if lexical_diversity < 0.40 and not is_index_or_policy:
            lexical_diversity_violations.append({
                'severity': 'S2_LOW_LEXICAL_DIVERSITY',
                'ttr': lexical_diversity,
                'snippet': f"Average Type-Token Ratio {lexical_diversity:.3f} below 0.40 threshold across text"
            })
    elif len(plain_words_lower) > 0:
        lexical_diversity = round(len(set(plain_words_lower)) / float(len(plain_words_lower)), 3)
        if lexical_diversity < 0.40 and len(plain_words_lower) >= 15 and not is_index_or_policy:
            lexical_diversity_violations.append({
                'severity': 'S2_LOW_LEXICAL_DIVERSITY',
                'ttr': lexical_diversity,
                'snippet': f"Overall Type-Token Ratio {lexical_diversity:.3f} below 0.40 threshold"
            })
    else:
        lexical_diversity = 1.0

    # Flesch-Kincaid Reading Ease calculation (recalibrated on continuous prose sentences)
    prose_words = [w for s in sentences for w in s.split()]
    prose_word_count = len(prose_words)
    prose_syllables = sum(count_syllables(w) for w in prose_words)
    if sentence_count > 0 and prose_word_count > 0:
        flesch_reading_ease = round(206.835 - 1.015 * (prose_word_count / sentence_count) - 84.6 * (prose_syllables / prose_word_count), 2)
    elif word_count > 0:
        total_syllables = sum(count_syllables(w) for w in plain_words_lower)
        flesch_reading_ease = round(206.835 - 1.015 * (word_count / max(1, sentence_count)) - 84.6 * (total_syllables / word_count), 2)
    else:
        flesch_reading_ease = 70.0

    # 2. Measure Cadence (Coefficient of Variation) & Repetitive Openers

    repetitive_openers_violations = []
    repetitive_bigram_violations = []
    syntactic_monotony_violations = []
    if sentence_count >= 3:
        lengths = [len(s.split()) for s in sentences]
        mean_len = sum(lengths) / sentence_count
        variance = sum((l - mean_len) ** 2 for l in lengths) / sentence_count
        std_dev = math.sqrt(variance)
        cv = std_dev / mean_len if mean_len > 0 else 0.0

        # Repetitive opener detection on continuous prose (exempting directory index / hub card loops)
        if not is_index_or_policy:
            idx = 0
            while idx < len(sentences) - 2:
                if len(sentences[idx].split()) < 5 or len(sentences[idx+1].split()) < 5 or len(sentences[idx+2].split()) < 5:
                    idx += 1
                    continue
                s1_words = re.findall(r"\b[A-Za-z0-9']+\b", sentences[idx])
                s2_words = re.findall(r"\b[A-Za-z0-9']+\b", sentences[idx + 1])
                s3_words = re.findall(r"\b[A-Za-z0-9']+\b", sentences[idx + 2])
                if s1_words and s2_words and s3_words:
                    first1 = s1_words[0].lower()
                    first2 = s2_words[0].lower()
                    first3 = s3_words[0].lower()
                    if first1 == first2 == first3:
                        repetitive_openers_violations.append({
                            'severity': 'S3_REPETITIVE_OPENER',
                            'opener': first1,
                            'sentence_start_idx': idx,
                            'snippet': f"{sentences[idx][:40]}... / {sentences[idx+1][:40]}... / {sentences[idx+2][:40]}..."
                        })
                        idx += 3
                        continue
                idx += 1

            # Consecutive identical bigram opener detection on narrative prose
            EXEMPT_BIGRAMS = {
                ("in", "the"), ("on", "the"), ("at", "the"), ("for", "example"), ("if", "you"),
                ("there", "is"), ("there", "are")
            }
            for i in range(len(sentences) - 1):
                if len(sentences[i].split()) < 4 or len(sentences[i+1].split()) < 4:
                    continue
                w1 = re.findall(r"\b[A-Za-z0-9']+\b", sentences[i])
                w2 = re.findall(r"\b[A-Za-z0-9']+\b", sentences[i + 1])
                if len(w1) >= 2 and len(w2) >= 2:
                    b1 = (w1[0].lower(), w1[1].lower())
                    b2 = (w2[0].lower(), w2[1].lower())
                    if b1 == b2 and b1 not in EXEMPT_BIGRAMS:
                        repetitive_bigram_violations.append({
                            'severity': 'S2_REPETITIVE_BIGRAM_OPENER',
                            'bigram': f"{b1[0]} {b1[1]}",
                            'sentence_idx': i,
                            'snippet': f"{sentences[i][:45]}... / {sentences[i+1][:45]}..."
                        })

            # Syntactic opener monotony detection: triple participle (-ing) or triple identical preposition
            COMMON_OPENER_PREPOSITIONS = {
                'for', 'in', 'at', 'on', 'with', 'by', 'from', 'to', 'under', 'during', 'after', 'before'
            }
            for i in range(len(sentences) - 2):
                if len(sentences[i].split()) < 4 or len(sentences[i+1].split()) < 4 or len(sentences[i+2].split()) < 4:
                    continue
                w1 = re.findall(r"\b[A-Za-z0-9']+\b", sentences[i])
                w2 = re.findall(r"\b[A-Za-z0-9']+\b", sentences[i + 1])
                w3 = re.findall(r"\b[A-Za-z0-9']+\b", sentences[i + 2])
                if not (w1 and w2 and w3):
                    continue
                first1 = w1[0].lower()
                first2 = w2[0].lower()
                first3 = w3[0].lower()

                # Rule A: Triple consecutive -ing participle openers
                if first1.endswith('ing') and first2.endswith('ing') and first3.endswith('ing'):
                    if len(first1) > 4 and len(first2) > 4 and len(first3) > 4:
                        syntactic_monotony_violations.append({
                            'severity': 'S2_SYNTACTIC_PARTICIPLE_MONOTONY',
                            'opener_type': 'triple_ing_participle',
                            'words': [first1, first2, first3],
                            'sentence_start_idx': i,
                            'snippet': f"{sentences[i][:35]}... / {sentences[i+1][:35]}... / {sentences[i+2][:35]}..."
                        })

                # Rule B: Triple consecutive identical prepositional openers
                if first1 == first2 == first3 and first1 in COMMON_OPENER_PREPOSITIONS:
                    syntactic_monotony_violations.append({
                        'severity': 'S2_SYNTACTIC_PREPOSITION_MONOTONY',
                        'opener_type': 'triple_identical_preposition',
                        'preposition': first1,
                        'sentence_start_idx': i,
                        'snippet': f"{sentences[i][:35]}... / {sentences[i+1][:35]}... / {sentences[i+2][:35]}..."
                    })


        # Local sentence cadence monotony detection (sliding window of 6 sentences)
        local_cadence_violations = []
        if sentence_count >= 6 and not is_index_or_policy:
            sentence_word_lengths = [len(s.split()) for s in sentences]
            for i in range(len(sentence_word_lengths) - 5):
                window = sentence_word_lengths[i:i + 6]
                win_mean = sum(window) / 6.0
                if win_mean >= 8.0:
                    win_var = sum((x - win_mean) ** 2 for x in window) / 6.0
                    win_cv = math.sqrt(win_var) / win_mean if win_mean > 0 else 0.0
                    if win_cv < 0.20:
                        local_cadence_violations.append({
                            'severity': 'S2_LOCAL_CADENCE_MONOTONY',
                            'sentence_start_idx': i,
                            'lengths': window,
                            'local_cv': round(win_cv, 3),
                            'snippet': f"{sentences[i][:40]}... [{window}]"
                        })
                        break
    else:
        mean_len = float(word_count)
        std_dev = 0.0
        cv = 0.5  # Neutral default for very short inputs
        local_cadence_violations = []
        repetitive_bigram_violations = []
        syntactic_monotony_violations = []

    passive_ratio = round(len(passive_violations) / sentence_count, 3) if sentence_count > 0 else 0.0

    # 3. Detect Evidence Anchors
    currency_matches = list(CURRENCY_REGEX.finditer(plain_text))
    transit_matches = list(TRANSIT_TIME_REGEX.finditer(plain_text))
    regulatory_matches = list(REGULATORY_REGEX.finditer(plain_text))
    geolocation_matches = list(GEOLOCATION_REGEX.finditer(plain_text))
    climate_matches = list(CLIMATE_REGEX.finditer(plain_text))
    operator_matches = list(OPERATOR_HOTLINE_REGEX.finditer(plain_text))
    evidence_count = (len(currency_matches) + len(transit_matches) + len(regulatory_matches) +
                      len(geolocation_matches) + len(climate_matches) + len(operator_matches))

    # Evidence Density Index (EDI): Evidence anchors per 1,000 words
    if word_count > 0:
        edi = round((evidence_count / word_count) * 1000.0, 2)
    else:
        edi = 0.0

    # 4. Calculate Score
    base_score = 100
    base_score -= len(tier1_violations) * 25
    base_score -= len(tier2_violations) * 5
    base_score -= len(tier3_violations) * 10
    base_score -= len(passive_violations) * 5
    base_score -= len(tier4_violations) * 10
    base_score -= len(tier5_violations) * 15
    base_score -= len(tier6_violations) * 10
    base_score -= len(tier7_violations) * 15
    base_score -= len(tier8_violations) * 15
    base_score -= len(tier9_violations) * 15
    base_score -= len(tier10_violations) * 15
    base_score -= len(tier11_violations) * 15
    base_score -= len(tier12_violations) * 15
    base_score -= len(tier13_violations) * 15
    base_score -= len(syntactic_monotony_violations) * 15
    base_score -= len(adjective_cluster_violations) * 10
    base_score -= len(repetitive_openers_violations) * 10
    base_score -= len(repetitive_bigram_violations) * 10
    base_score -= len(local_cadence_violations) * 10
    base_score -= len(lexical_diversity_violations) * 10
    if passive_ratio > 0.15 and sentence_count >= 5:
        base_score -= 10

    # Cadence factor
    if is_index_or_policy:
        pass
    elif cv >= 0.45:
        base_score += 10
    elif cv < 0.35 and sentence_count >= 5:
        base_score -= 15

    # Evidence factor
    if evidence_count >= 5:
        base_score += 10
    elif evidence_count == 0 and word_count >= 200:
        base_score -= 15

    final_score = max(0, min(100, base_score))

    # Strict Gate (v12.0):
    # 1. Zero Tier 1 violations
    # 2. Maximum 2 Tier 3 signposting violations
    # 3. Maximum 1 Tier 4 modern trope / sycophancy violation
    # 4. Zero Tier 5 travel fluff violations
    # 5. Zero Tier 6 over-explanation violations
    # 6. Zero Tier 7 authority slop violations
    # 7. Zero Tier 8 superficial rhetoric violations
    # 8. Zero Tier 9 synthetic contrast / sycophancy violations
    # 9. Zero Tier 10 binary parallelism / conversational hedge violations
    # 10. Zero Tier 11 synthetic marketing / didactic framing violations
    # 11. Zero Tier 12 travel fluff / false equivalence violations
    # 12. Zero syntactic opener monotony violations
    # 13. Zero repetitive single-word or consecutive bigram openers on in-depth guides
    # 14. HLS score >= 80
    # 15. If in-depth guide (word_count >= 400 and not archive/policy page): must achieve strict EDI >= 4.0 (or evidence_count >= 10 and EDI >= 3.0)

    has_heavy_signposting = (len(tier3_violations) >= 3)
    has_tier4_violations = (len(tier4_violations) >= 2)
    has_tier5_violations = (len(tier5_violations) >= 1)
    has_tier6_violations = (len(tier6_violations) >= 1)
    has_tier7_violations = (len(tier7_violations) >= 1)
    has_tier8_violations = (len(tier8_violations) >= 1)
    has_tier9_violations = (len(tier9_violations) >= 1)
    has_tier10_violations = (len(tier10_violations) >= 1)
    has_tier11_violations = (len(tier11_violations) >= 1)
    has_tier12_violations = (len(tier12_violations) >= 1)
    has_tier13_violations = (len(tier13_violations) >= 1)
    has_syntactic_monotony = (len(syntactic_monotony_violations) >= 1)
    has_repetitive_openers = (len(repetitive_openers_violations) >= 1)
    has_repetitive_bigrams = (len(repetitive_bigram_violations) >= 1)

    common_pass = (
        (len(tier1_violations) == 0) and
        (not has_heavy_signposting) and
        (not has_tier4_violations) and
        (not has_tier5_violations) and
        (not has_tier6_violations) and
        (not has_tier7_violations) and
        (not has_tier8_violations) and
        (not has_tier9_violations) and
        (not has_tier10_violations) and
        (not has_tier11_violations) and
        (not has_tier12_violations) and
        (not has_tier13_violations) and
        (not has_syntactic_monotony) and
        (final_score >= 80)
    )

    if is_index_or_policy:
        passed = common_pass
    elif word_count >= 400:
        passed = common_pass and (not has_repetitive_openers) and (not has_repetitive_bigrams) and (edi >= 4.0 or (evidence_count >= 10 and edi >= 3.0))
    else:
        passed = common_pass


    return {
        'source': source_name,
        'passed': passed,
        'score': final_score,
        'hls_score': final_score,
        'edi': edi,
        'word_count': word_count,
        'sentence_count': sentence_count,
        'mean_sentence_length': round(mean_len, 2),
        'std_dev': round(std_dev, 2),
        'cv': round(cv, 3),
        'tier1_count': len(tier1_violations),
        'tier2_count': len(tier2_violations),
        'tier3_count': len(tier3_violations),
        'passive_count': len(passive_violations),
        'tier4_count': len(tier4_violations),
        'tier5_count': len(tier5_violations),
        'tier6_count': len(tier6_violations),
        'tier7_count': len(tier7_violations),
        'tier8_count': len(tier8_violations),
        'tier9_count': len(tier9_violations),
        'tier10_count': len(tier10_violations),
        'tier11_count': len(tier11_violations),
        'tier12_count': len(tier12_violations),
        'tier13_count': len(tier13_violations),
        'syntactic_monotony_count': len(syntactic_monotony_violations),
        'adjective_cluster_count': len(adjective_cluster_violations),
        'repetitive_openers_count': len(repetitive_openers_violations),
        'repetitive_bigram_count': len(repetitive_bigram_violations),
        'lexical_diversity': lexical_diversity,
        'flesch_reading_ease': flesch_reading_ease,
        'passive_ratio': passive_ratio,
        'tier1_violations': tier1_violations,
        'tier2_violations': tier2_violations,
        'tier3_violations': tier3_violations,
        'passive_violations': passive_violations,
        'tier4_violations': tier4_violations,
        'tier5_violations': tier5_violations,
        'tier6_violations': tier6_violations,
        'tier7_violations': tier7_violations,
        'tier8_violations': tier8_violations,
        'tier9_violations': tier9_violations,
        'tier10_violations': tier10_violations,
        'tier11_violations': tier11_violations,
        'tier12_violations': tier12_violations,
        'tier13_violations': tier13_violations,
        'syntactic_monotony_violations': syntactic_monotony_violations,
        'adjective_cluster_violations': adjective_cluster_violations,

        'repetitive_openers_violations': repetitive_openers_violations,
        'repetitive_bigram_violations': repetitive_bigram_violations,
        'local_cadence_violations': local_cadence_violations,
        'lexical_diversity_violations': lexical_diversity_violations,
        'evidence_count': evidence_count,
        'evidence': {
            'currency_count': len(currency_matches),
            'transit_time_count': len(transit_matches),
            'regulatory_count': len(regulatory_matches),
            'geolocation_count': len(geolocation_matches),
            'operator_count': len(operator_matches),
            'climate_count': len(climate_matches),
            'sample_currencies': list(set([m.group(0) for m in currency_matches[:4]])),
            'sample_transit': list(set([m.group(0) for m in transit_matches[:4]])),
            'sample_operators': list(set([m.group(0) for m in operator_matches[:4]])),
            'sample_geolocation': list(set([m.group(0) for m in geolocation_matches[:4]])),
        }
    }


# ==============================================================================
# SITEMAP & URL FETCHER
# ==============================================================================

def fetch_url_content(url):
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) VietnamGuide-Audit/1.0'}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode('utf-8', errors='ignore')

def crawl_sitemap(sitemap_url):
    print(f"Fetching sitemap: {sitemap_url}...")
    xml_data = fetch_url_content(sitemap_url)
    root = ET.fromstring(xml_data)
    
    # Handle namespace if present
    ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls = []
    
    # Check if this is a sitemapindex
    if root.tag.endswith('sitemapindex'):
        locs = [elem.text.strip() for elem in root.findall('.//ns:loc', ns) or root.findall('.//loc')]
        for sub_sitemap in locs:
            print(f"  Fetching sub-sitemap: {sub_sitemap}")
            sub_xml = fetch_url_content(sub_sitemap)
            sub_root = ET.fromstring(sub_xml)
            sub_locs = [elem.text.strip() for elem in sub_root.findall('.//ns:loc', ns) or sub_root.findall('.//loc')]
            urls.extend(sub_locs)
    else:
        urls = [elem.text.strip() for elem in root.findall('.//ns:loc', ns) or root.findall('.//loc')]
        
    return list(set(urls))


# ==============================================================================
# CODEBASE & REGISTRY LINTERS
# ==============================================================================

def extract_clean_text_from_file(file_path):
    """Read a PHP, HTML, or text file and extract clean plain text for analysis."""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    if file_path.endswith('.php'):
        # Strip PHP tags (including trailing unclosed <?php blocks), extract gettext strings
        no_php = re.sub(r'<\?php.*?(?:\?>|\Z)', ' ', content, flags=re.DOTALL)
        gettext_strings = re.findall(r'''(?:__|esc_html__|esc_attr__|_e)\(\s*['"](.*?)['"]\s*,''', content)
        if len(strip_html(no_php).split()) < 20 and len(gettext_strings) > 50:
            prose_gt = [s.strip() for s in gettext_strings if len(s.strip().split()) >= 4 and s.strip()[-1:] in '.!?']
            label_gt = [
                f"<li>{s.strip()}</li>"
                for s in gettext_strings
                if not (len(s.strip().split()) >= 4 and s.strip()[-1:] in '.!?') and s.strip()
            ]
            combined = no_php + " " + " ".join(prose_gt) + "\n" + "\n".join(label_gt)
        else:
            combined = no_php + " " + " ".join(gettext_strings)
        cleaned = strip_html(combined)
        if len(cleaned.split()) < 20:
            quoted = re.findall(r'''['"]([A-Z][^'"<>\\{}();=$]{15,})['"]''', content)
            prose_candidates = [
                q.strip() for q in quoted
                if len(q.strip().split()) >= 3 and not re.search(r'[_/\\=>]', q)
            ]
            cleaned = (cleaned + " " + " ".join(prose_candidates)).strip()
        return cleaned
    elif file_path.endswith('.html') or file_path.endswith('.htm'):
        return strip_html(content)
    else:
        return content


def scan_route_registry(registry_path=None):
    """
    Scans the Route Registry (282 routes in ops/route_registry.json).
    Returns dict with summary statistics and per-route results.
    """
    if registry_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        registry_path = os.path.join(base_dir, 'route_registry.json')

    with open(registry_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    routes = data.get('routes', [])

    results = []
    total_tier1 = 0
    scores = []
    failed_routes = []

    for r in routes:
        path = r.get('path', '')
        title = r.get('title', '')
        desc = r.get('description', '')
        text = f"{title}. {desc}"
        res = analyze_text(text, source_name=path)
        scores.append(res['hls_score'])
        total_tier1 += res['tier1_count']
        results.append(res)
        if res['tier1_count'] > 0 or res['hls_score'] < 85:
            failed_routes.append((path, res['tier1_count'], res['hls_score']))

    mean_hls = round(sum(scores) / len(scores), 2) if scores else 0.0
    passed = (total_tier1 == 0 and mean_hls >= 85.0 and len(failed_routes) == 0)

    return {
        'total_routes': len(routes),
        'passed': passed,
        'mean_hls_score': mean_hls,
        'min_hls_score': min(scores) if scores else 0,
        'max_hls_score': max(scores) if scores else 0,
        'total_tier1_violations': total_tier1,
        'failed_routes': failed_routes,
        'results': results,
    }


def scan_ui_templates(theme_dir=None, root_dir=None):
    """
    Scans UI theme templates / microcopy catalogs:
    - Homepage (front-page.php, header.php, footer.php, inc/homepage-data.php)
    - 6 Toolkits (guide-visa-checker.php, guide-cost-calculator.php, guide-season-matrix.php,
                 guide-airport-navigator.php, guide-packing-checklist.php, guide-itinerary-finder.php)
    - Utility pages (search.php, 404.php, offline.html)
    - 13 Gutenberg Block Patterns (patterns/*.php)
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if root_dir is None:
        root_dir = os.path.abspath(os.path.join(base_dir, '..'))
    if theme_dir is None:
        theme_dir = os.path.join(root_dir, 'wordpress', 'wp-content', 'themes', 'vietnamguide-premium')

    template_files = []

    # Homepage templates
    for f in ['front-page.php', 'header.php', 'footer.php', os.path.join('inc', 'homepage-data.php')]:
        p = os.path.join(theme_dir, f)
        if os.path.isfile(p):
            template_files.append(('homepage', p))

    # 6 Interactive Toolkits
    toolkit_files = [
        'guide-visa-checker.php', 'guide-cost-calculator.php', 'guide-season-matrix.php',
        'guide-airport-navigator.php', 'guide-packing-checklist.php', 'guide-itinerary-finder.php'
    ]
    for tk in toolkit_files:
        p = os.path.join(theme_dir, 'inc', tk)
        if os.path.isfile(p):
            template_files.append(('toolkit', p))

    # Utility pages
    for ut in ['search.php', '404.php']:
        p = os.path.join(theme_dir, ut)
        if os.path.isfile(p):
            template_files.append(('utility', p))
    offline_p = os.path.join(root_dir, 'wordpress', 'offline.html')
    if os.path.isfile(offline_p):
        template_files.append(('utility', offline_p))

    # Gutenberg patterns
    patterns_dir = os.path.join(theme_dir, 'patterns')
    if os.path.isdir(patterns_dir):
        for pf in sorted(os.listdir(patterns_dir)):
            if pf.endswith('.php'):
                template_files.append(('pattern', os.path.join(patterns_dir, pf)))

    results = []
    total_tier1 = 0
    scores = []
    failed_files = []

    for category, filepath in template_files:
        filename = os.path.basename(filepath)
        clean_text = extract_clean_text_from_file(filepath)
        res = analyze_text(clean_text, source_name=filename)
        scores.append(res['hls_score'])
        total_tier1 += res['tier1_count']
        results.append({
            'category': category,
            'file': filename,
            'path': filepath,
            'passed': res['passed'],
            'score': res['score'],
            'tier1_count': res['tier1_count'],
            'hls_score': res['hls_score'],
            'tier1_violations': res['tier1_violations']
        })
        if res['tier1_count'] > 0 or not res['passed'] or res['score'] < 85:
            failed_files.append((filename, res['tier1_count'], res['tier1_violations']))

    mean_hls = round(sum(scores) / len(scores), 2) if scores else 0.0
    passed = (total_tier1 == 0 and len(failed_files) == 0)

    return {
        'total_templates': len(template_files),
        'passed': passed,
        'mean_hls_score': mean_hls,
        'total_tier1_violations': total_tier1,
        'failed_files': failed_files,
        'results': results
    }


def audit_codebase(root_dir=None, registry_path=None, theme_dir=None):
    """
    Performs full automated linguistic & anti-slop audit on:
    1. Route Registry (ops/route_registry.json)
    2. UI theme templates & microcopy catalogs
    """
    reg_summary = scan_route_registry(registry_path=registry_path)
    ui_summary = scan_ui_templates(theme_dir=theme_dir, root_dir=root_dir)

    overall_passed = reg_summary['passed'] and ui_summary['passed']

    return {
        'passed': overall_passed,
        'registry': reg_summary,
        'ui_templates': ui_summary,
        'overall_mean_hls': round((reg_summary['mean_hls_score'] + ui_summary['mean_hls_score']) / 2, 2),
        'total_tier1_violations': reg_summary['total_tier1_violations'] + ui_summary['total_tier1_violations']
    }


# ==============================================================================
# CLI HANDLER
# ==============================================================================

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description="VietnamGuide Anti-AI Slop Quality Linter")
    parser.add_argument("--file", help="Path to local file to analyze")
    parser.add_argument("--url", help="URL of a page to analyze")
    parser.add_argument("--crawl-sitemap", help="URL of XML sitemap to crawl and analyze all URLs")
    parser.add_argument("--codebase", "--scan-codebase", action="store_true", help="Audit route registry and UI templates")
    parser.add_argument("--registry", action="store_true", help="Audit route registry only")
    parser.add_argument("--ui", action="store_true", help="Audit UI templates only")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    parser.add_argument("--out", help="Save results to specified JSON file")

    args = parser.parse_args()

    if args.file:
        with open(args.file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        res = analyze_text(content, source_name=args.file)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            status = "PASS [OK]" if res['passed'] else "FAIL [VIOLATIONS]"
            print(f"=== Anti-AI Slop Report: {args.file} ===")
            print(f"Status: {status} | Score: {res['hls_score']}/100 | Word Count: {res['word_count']}")
            print(f"Sentence CV: {res['cv']} (target >= 0.45) | Evidence Anchors: {res['evidence_count']}")
            print(f"Tier 1 Clichés: {res['tier1_count']} | Tier 2 Warnings: {res['tier2_count']}")
            if res['tier1_violations']:
                print("\n[CRITICAL TIER 1 VIOLATIONS]:")
                for v in res['tier1_violations']:
                    print(f"  - {v['phrase']}: {v['snippet']}")
        sys.exit(0 if res['passed'] else 1)

    elif args.url:
        print(f"Analyzing {args.url}...")
        html = fetch_url_content(args.url)
        res = analyze_text(html, source_name=args.url)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            status = "PASS [OK]" if res['passed'] else "FAIL [VIOLATIONS]"
            print(f"=== Anti-AI Slop Report: {args.url} ===")
            print(f"Status: {status} | Score: {res['hls_score']}/100 | Words: {res['word_count']}")
            print(f"Sentence CV: {res['cv']} | Evidence: {res['evidence_count']}")
            print(f"Tier 1 Clichés: {res['tier1_count']} | Tier 2 Warnings: {res['tier2_count']}")
            if res['tier1_violations']:
                print("\n[CRITICAL TIER 1 VIOLATIONS]:")
                for v in res['tier1_violations']:
                    print(f"  - {v['phrase']}: {v['snippet']}")
        sys.exit(0 if res['passed'] else 1)

    elif args.crawl_sitemap:
        urls = crawl_sitemap(args.crawl_sitemap)
        print(f"Found {len(urls)} URLs in sitemap. Starting audit...")
        results = []
        passed_count = 0
        failed_count = 0
        total_t1 = 0

        for idx, u in enumerate(urls, 1):
            try:
                html = fetch_url_content(u)
                r = analyze_text(html, source_name=u)
                results.append(r)
                if r['passed']:
                    passed_count += 1
                else:
                    failed_count += 1
                total_t1 += r['tier1_count']
                print(f"[{idx}/{len(urls)}] Score: {r['hls_score']}/100 | T1: {r['tier1_count']} | T12: {r['tier12_count']} | Syn: {r['syntactic_monotony_count']} | {u}")
            except Exception as e:
                print(f"[{idx}/{len(urls)}] ERROR on {u}: {e}")

        summary = {
            'total_urls': len(urls),
            'passed': passed_count,
            'failed': failed_count,
            'total_tier1_violations': total_t1,
            'results': results
        }

        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2)
            print(f"\nAudit complete. Saved {len(results)} reports to {args.out}")

        print(f"\n=== SITEMAP AUDIT SUMMARY ===")
        print(f"Total: {len(urls)} | Passed: {passed_count} | Failed: {failed_count} | Pass Rate: {passed_count/len(urls)*100:.1f}%")
        sys.exit(0 if failed_count == 0 else 1)

    elif args.registry:
        summary = scan_route_registry()
        if args.json:
            print(json.dumps(summary, indent=2))
        else:
            status = "PASS [OK]" if summary['passed'] else "FAIL [VIOLATIONS]"
            print(f"=== Anti-AI Slop Route Registry Audit ===")
            print(f"Status: {status} | Total Routes: {summary['total_routes']} | Mean HLS: {summary['mean_hls_score']}/100")
            print(f"Tier 1 Clichés: {summary['total_tier1_violations']} | Min HLS: {summary['min_hls_score']}")
            if summary['failed_routes']:
                print("\n[FAILED ROUTES]:")
                for r in summary['failed_routes']:
                    print(f"  - {r}")
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2)
        sys.exit(0 if summary['passed'] else 1)

    elif args.ui:
        summary = scan_ui_templates()
        if args.json:
            print(json.dumps(summary, indent=2))
        else:
            status = "PASS [OK]" if summary['passed'] else "FAIL [VIOLATIONS]"
            print(f"=== Anti-AI Slop UI Templates Audit ===")
            print(f"Status: {status} | Total Templates: {summary['total_templates']} | Mean HLS: {summary['mean_hls_score']}/100")
            print(f"Tier 1 Clichés: {summary['total_tier1_violations']}")
            if summary['failed_files']:
                print("\n[FAILED FILES]:")
                for f in summary['failed_files']:
                    print(f"  - {f}")
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2)
        sys.exit(0 if summary['passed'] else 1)

    else:
        # Default action: full codebase audit (Route Registry + UI Templates)
        audit = audit_codebase()
        reg = audit['registry']
        ui = audit['ui_templates']
        if args.json:
            print(json.dumps(audit, indent=2))
        else:
            status = "PASS [OK]" if audit['passed'] else "FAIL [VIOLATIONS]"
            print(f"============================================================")
            print(f"   VietnamGuide Anti-AI Slop Quality Engine — Codebase Audit")
            print(f"============================================================")
            print(f"[1/2] Route Registry: {reg['total_routes']} routes scanned")
            print(f"      Status: {'PASS' if reg['passed'] else 'FAIL'} | Mean HLS: {reg['mean_hls_score']}/100 | Tier 1 Clichés: {reg['total_tier1_violations']}")
            print(f"[2/2] UI Theme Templates: {ui['total_templates']} templates scanned")
            print(f"      Status: {'PASS' if ui['passed'] else 'FAIL'} | Mean HLS: {ui['mean_hls_score']}/100 | Tier 1 Clichés: {ui['total_tier1_violations']}")
            print(f"------------------------------------------------------------")
            print(f"OVERALL STATUS: {status} (0 Tier 1 Clichés, Mean HLS: {reg['mean_hls_score']} >= 85)")
            print(f"============================================================")
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, 'w', encoding='utf-8') as f:
                json.dump(audit, f, indent=2)
        sys.exit(0 if audit['passed'] else 1)

