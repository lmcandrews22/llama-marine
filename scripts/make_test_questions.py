"""Write the 60 held-back test questions.

Each one: id, topic, fill_in (for versions A and B, which can't chat),
question (for versions C and D), answer (the answer key, never shown to the model),
source (where the answer comes from), in_training (is that source in the pretraining pile?).

These exact questions must NEVER go into the Q&A training pairs (step 8).
Output: tests/questions.jsonl and tests/questions.md
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
Q = []

def add(topic, fill_in, question, answer, source, in_training=True):
    Q.append({"id": f"{topic[:3].upper()}-{sum(q['topic'] == topic for q in Q) + 1:02d}",
              "topic": topic, "fill_in": fill_in, "question": question, "answer": answer,
              "source": source, "in_training": in_training})

NAV = "navigation rules"
add(NAV, "A sternlight is a white light showing over an arc of the horizon of",
    "What color is a boat's sternlight, and how wide an arc does it show?",
    "White, over an arc of 135 degrees (67.5 degrees on each side from dead astern).", "Navigation Rules, Rule 21")
add(NAV, "Sidelights are a green light on the starboard side and",
    "What color is the sidelight on the port side of a boat?",
    "Red (green is on the starboard side). Each shows over 112.5 degrees.", "Navigation Rules, Rule 21")
add(NAV, "When two power-driven vessels meet head-on, each shall alter her course to",
    "Two powerboats are heading straight at each other. What should each one do?",
    "Each turns to starboard (right) so they pass port side to port side.", "Navigation Rules, Rule 14")
add(NAV, "When two power-driven vessels are crossing, the vessel which has the other on her own starboard side shall",
    "Two powerboats are crossing paths. Which one has to give way?",
    "The vessel that has the other on its starboard (right) side keeps out of the way.", "Navigation Rules, Rule 15")
add(NAV, "Any vessel overtaking any other shall",
    "I'm passing a slower boat from behind. Who has to stay clear?",
    "The overtaking vessel (the one passing) must keep out of the way of the boat being overtaken.", "Navigation Rules, Rule 13")
add(NAV, "A power-driven vessel underway shall keep out of the way of a vessel not under command, a vessel restricted in her ability to maneuver, a vessel engaged in fishing, and",
    "Does a powerboat have to stay out of the way of a sailboat?",
    "Yes. A power-driven vessel must keep out of the way of a sailing vessel (and of vessels not under command, restricted in ability to maneuver, or engaged in fishing).", "Navigation Rules, Rule 18")
add(NAV, "A vessel at anchor of less than 50 meters in length may exhibit, where it can best be seen,",
    "What light does a small boat show when it's anchored at night?",
    "One all-round white light where it can best be seen (for vessels under 50 meters).", "Navigation Rules, Rule 30")
add(NAV, "A prolonged blast means a blast of from",
    "How long is a 'prolonged blast' on a horn, and how long is a short blast?",
    "Prolonged: 4 to 6 seconds. Short: about 1 second.", "Navigation Rules, Rule 32")
add(NAV, "A vessel in doubt about another vessel's intentions shall immediately indicate such doubt by giving",
    "What's the danger or doubt signal on a boat horn?",
    "At least five short and rapid blasts.", "Navigation Rules, Rule 34")
add(NAV, "In restricted visibility, a power-driven vessel making way through the water shall sound, at intervals of not more than 2 minutes,",
    "What sound signal does a powerboat make while moving through fog?",
    "One prolonged blast at least every 2 minutes (two prolonged blasts if underway but stopped).", "Navigation Rules, Rule 35")

SEA = "seamanship and safety"
add(SEA, "All recreational vessels must carry one wearable life jacket for each person on board, and any boat 16 feet and longer must also carry",
    "What life jackets does a 20-foot boat need?",
    "One wearable life jacket per person, plus one throwable device (Type IV), since it's 16 feet or longer.", "Coast Guard Boater's Guide")
add(SEA, "Registration numbers on a boat must be in plain, vertical block characters not less than",
    "How tall do the registration numbers on my boat have to be?",
    "At least 3 inches tall, in plain vertical block letters, contrasting with the hull.", "Coast Guard Boater's Guide")
add(SEA, "The state registration validation decal must be placed within",
    "Where does the registration sticker go on my boat?",
    "Within six inches of the registration number (check state rules for details).", "Coast Guard Boater's Guide")
add(SEA, "Fire extinguishers required on boats are marine type, hand portable, and of Class",
    "What kind of fire extinguisher does my boat need?",
    "Coast Guard-approved Class B marine-type, hand-portable extinguishers (Class B is for flammable liquids like gasoline and oil).", "Coast Guard Boater's Guide")
add(SEA, "MAYDAY, spoken three times, is a distress call meaning",
    "When should I call MAYDAY on the radio?",
    "Only when a person or boat is in grave and imminent danger and needs immediate help. It's the highest-priority call, said three times, on Channel 16 (or 2182 kHz).", "Coast Guard Boat Crew Seamanship Manual")
add(SEA, "PAN-PAN, repeated three times, means the calling station has",
    "What's the difference between MAYDAY and PAN-PAN?",
    "PAN-PAN is an urgency call: a very urgent message about safety, but not grave, imminent danger. MAYDAY is for grave and imminent danger.", "Coast Guard Boat Crew Seamanship Manual")
add(SEA, "VHF Channel 16, frequency 156.800 MHz, is used for",
    "What is VHF Channel 16 used for?",
    "The international calling and distress channel (156.800 MHz): distress calls, urgent safety broadcasts, and first contact before switching to a working channel.", "Coast Guard Boat Crew Seamanship Manual")
add(SEA, "When someone falls overboard, the first crewmember to see it should call out",
    "Someone just fell off my boat. What's the first thing the person who saw it should do?",
    "Shout 'MAN OVERBOARD' and which side, then keep the person in sight and keep pointing at them.", "Coast Guard Boat Crew Seamanship Manual")
add(SEA, "The rule of thumb for sizing a cleat is that the line should be 1/16 inch in diameter for each",
    "What size cleat do I need for half-inch line?",
    "About an 8-inch cleat. Rule of thumb: 1/16 inch of line diameter per inch of cleat length (3/8-inch line = 6-inch cleat).", "Coast Guard Boat Crew Seamanship Manual")
add(SEA, "An advantage of the Anderson turn for recovering a person in the water is that it is",
    "What's good and bad about the Anderson turn for man overboard?",
    "It's the fastest recovery method, but it isn't meant for single-propeller boats.", "Coast Guard Boat Crew Seamanship Manual")

HAR = "harbors and coastline"
add(HAR, "Mariners are asked not to request openings of the Casco Bay Bridge on weekdays from",
    "When should I avoid asking for the Casco Bay Bridge in Portland, Maine to open?",
    "Weekday commuter hours: 0700 to 0900 and 1600 to 1800, Monday through Friday (a voluntary request).", "Coast Pilot 1, Chapter 8")
add(HAR, "Vessels passing through the Casco Bay Bridge span should keep to a voluntary speed limit of",
    "What speed should I go through the Casco Bay Bridge?",
    "A voluntary maximum of 4 to 6 knots over the ground, unless more speed is needed for steerage. Watch for crosscurrents toward South Portland.", "Coast Pilot 1, Chapter 8")
add(HAR, "Upper Hell Gate, the narrowest part of the passage in the Sasanoa River area of Maine, is about",
    "How narrow is Upper Hell Gate in Maine?",
    "About 60 yards wide.", "Coast Pilot 1, Chapter 8")
add(HAR, "The Golden Gate Bridge has a clearance at the center of the channel span of",
    "How much clearance is there under the Golden Gate Bridge?",
    "231 feet at the center of the channel span (about 212 to 213 feet at the tower piers).", "Coast Pilot 7, Chapter 7")
add(HAR, "The Columbia River bar is dangerous because",
    "Why is the Columbia River bar so dangerous?",
    "Sudden, unpredictable changes in current, often with breakers. Ebb currents on the north side can reach 6 to 8 knots.", "Coast Pilot 10, Chapter 5")
add(HAR, "Waves moving into shallow water become steeper and break when the depth is about",
    "At what depth do waves start breaking over a shoal?",
    "When the depth is about 1.3 times the wave height. Opposing tidal currents make them steeper.", "Coast Pilot 4, Chapter 3")
add(HAR, "Vessels of medium draft can enter the Gulf of Maine through Vineyard and Nantucket Sounds, where the controlling depth is",
    "How deep is the route through Vineyard and Nantucket Sounds?",
    "Controlling depth of 32 feet.", "Coast Pilot 1, Chapter 3")
add(HAR, "Lisianski Inlet in southeast Alaska runs in a general southeast direction for about",
    "How long is Lisianski Inlet in Alaska?",
    "About 21.5 miles.", "Coast Pilot 8")
add(HAR, "Fleming Key Cut at Key West carries a depth of about",
    "Can I take my boat through Fleming Key Cut at Key West?",
    "Only with care: about 6 feet of depth, very strong tidal currents, not recommended for low-powered boats, and an 18-foot fixed bridge.", "Coast Pilot 4, Chapter 11")
add(HAR, "A seiche is",
    "What is a seiche?",
    "A standing (stationary) up-and-down wave in a body of water, lasting a few minutes to an hour or more, usually caused by strong winds or pressure changes.", "Coast Pilot, Chapter 1 (general information)")

ACC = "accident reports"
add(ACC, "The probable cause of the sinking of El Faro was the captain's",
    "Why did the cargo ship El Faro sink in 2015?",
    "The captain didn't do enough to avoid Hurricane Joaquin, didn't use the latest weather information, and mustered the crew too late. All 33 aboard died.", "NTSB report on El Faro")
add(ACC, "The fire aboard the dive boat Conception grew undetected because the company did not ensure that",
    "What went wrong on the dive boat Conception?",
    "The company didn't ensure a roving night watch, so a fire grew undetected. There was also no smoke detection in all sleeping spaces and poor escape routes. 34 died.", "NTSB report on Conception")
add(ACC, "The duck boat Stretch Duck 7 sank on Table Rock Lake because the company kept running tours after",
    "Why did the Branson duck boat sink in 2018?",
    "The company kept running tours after a severe thunderstorm warning. A derecho hit, and waves flooded in through a non-weathertight hatch on the bow.", "NTSB report on Stretch Duck 7")
add(ACC, "The car carrier Golden Ray capsized because the chief officer made an error entering",
    "Why did the Golden Ray capsize leaving Brunswick, Georgia?",
    "The chief officer entered ballast amounts wrong in the stability program, so the ship had too little stability and rolled over during a turn.", "NTSB report on Golden Ray")
add(ACC, "The fishing vessel Scandies Rose capsized because of inaccurate stability instructions combined with",
    "What sank the crab boat Scandies Rose?",
    "Inaccurate stability instructions plus heavy, uneven ice buildup from conditions worse than forecast.", "NTSB report on Scandies Rose")
add(ACC, "The liftboat SEACOR Power capsized when it was struck by",
    "Why did the SEACOR Power capsize?",
    "Severe thunderstorm winds beyond the vessel's operating limits caused a loss of stability.", "NTSB report on SEACOR Power")
add(ACC, "The containership Dali lost power before hitting the Key Bridge because of",
    "Why did the Dali lose power before hitting the Key Bridge?",
    "A blackout caused by a loose signal wire at a terminal block (from improperly installed wire-label banding), which cut propulsion and steering.", "NTSB report on Dali")
add(ACC, "The Susan K tow struck the Natchez-Vidalia Bridge because the captain's complacency led to",
    "What caused the Susan K tow to hit the Natchez-Vidalia Bridge?",
    "Captain complacency: he wasn't paying attention to the tow's position as it approached the bridge.", "NTSB report on Susan K")
add(ACC, "The charter fishing boat Jig Strike sank after",
    "Why did the charter boat Jig Strike sink?",
    "Most likely the fiberglass hull sheathing delaminated and a large section of the plywood-and-fiberglass hull separated while underway.", "NTSB report on Jig Strike")
add(ACC, "Between 2000 and 2020, US commercial fishing vessel accidents caused",
    "How dangerous is commercial fishing in the US?",
    "One of the deadliest jobs: from 2000 to 2020 there were 805 deaths, 164 missing and 2,122 injured in commercial fishing vessel accidents (Coast Guard figures).", "NTSB report on Scandies Rose")

FISH = "fish and marine life"
add(FISH, "Atlantic cod can weigh up to",
    "How big do Atlantic cod get?",
    "Up to 77 pounds and 51 inches long, living more than 20 years.", "NOAA species page: Atlantic cod")
add(FISH, "Male Jonah crabs can grow up to",
    "How big do Jonah crabs get?",
    "Up to about 6 inches (females) and 9 inches (males), weighing 1 to 2 pounds.", "NOAA species page: Jonah crab")
add(FISH, "North Atlantic right whales can grow up to",
    "How big is a North Atlantic right whale?",
    "Up to 52 feet and 140,000 pounds, living up to 70 years.", "NOAA species page: North Atlantic right whale")
add(FISH, "North Atlantic right whales give birth in calving grounds off",
    "Where do North Atlantic right whales have their calves?",
    "In shallow coastal waters off North Carolina, South Carolina, Georgia and Florida (critical habitat from Cape Fear to below Cape Canaveral).", "NOAA species page: North Atlantic right whale")
add(FISH, "Striped bass are anadromous, meaning they live in the ocean but",
    "Where do striped bass spawn?",
    "They're anadromous: they live in the ocean and migrate to fresh or brackish water in spring to spawn.", "NOAA species page: Atlantic striped bass")
add(FISH, "An American lobster's two big claws are a crusher claw and a",
    "Why are a lobster's two claws different?",
    "One is a big-toothed crusher claw for breaking shells, the other a finer ripper claw for tearing soft flesh.", "NOAA species page: American lobster")
add(FISH, "Atlantic salmon usually weigh 8 to 12 pounds and live",
    "How long do Atlantic salmon live?",
    "About 4 to 6 years. They usually weigh 8 to 12 pounds (up to 30) and reach about 30 inches.", "NOAA species page: Atlantic salmon")
add(FISH, "Haddock usually weigh between",
    "How big is a typical haddock?",
    "Between 2 and 7 pounds, 1 to 3 feet long at maturity, living 10 or more years.", "NOAA species page: Haddock")
add(FISH, "Killer whales can grow up to 32 feet long and weigh up to",
    "How big do killer whales get?",
    "Up to 32 feet and 11 tons, living 30 to 90 years.", "NOAA species page: Killer whale")
add(FISH, "Atlantic sturgeon can grow up to 14 feet long and weigh up to",
    "How big can an Atlantic sturgeon get?",
    "Up to 14 feet and 800 pounds, living up to 60 years.", "NOAA species page: Atlantic sturgeon")

LOOK = "lookup only (current rules)"
add(LOOK, "In Maine in 2026, a person may keep one striped bass per day, between",
    "What's the striped bass limit in Maine this year?",
    "1 fish per day, 28 to 31 inches total length (inclusive). Season is open all year statewide, with special rules on the Kennebec watershed. Bait fishing requires circle hooks.", "Maine DMR 2026 Striped Bass Regulations", False)
add(LOOK, "Fishing for striped bass in federal waters, more than 3 miles from shore, is",
    "Can I fish for striped bass more than 3 miles offshore?",
    "No. It's illegal to fish for, take or possess striped bass in federal waters (the EEZ, beyond 3 miles).", "Maine DMR 2026 Striped Bass Regulations; 50 CFR 697", False)
add(LOOK, "Under federal rules, a child under 13 aboard a moving recreational boat must be",
    "Does my 10-year-old have to wear a life jacket on our boat?",
    "Under federal rules, yes: a child under 13 must wear a Coast Guard-approved life jacket while the boat is underway, unless below decks or in an enclosed cabin. States can have their own rules.", "33 CFR 175.15", False)
add(LOOK, "In the right whale seasonal management area off the Southeast US, vessels must travel at",
    "Is there a speed limit for right whales off Georgia and Florida?",
    "Yes: 10 knots or less from November 15 to April 15 in the Southeast US seasonal management area (applies to vessels 65 feet and longer).", "50 CFR 224.105", False)
add(LOOK, "In Maine, a person may not operate a watercraft faster than headway speed while within",
    "How fast can I go near shore on a Maine lake?",
    "Headway speed only within the water safety zone (200 feet from any shoreline), or in a marina or anchorage, with some exceptions such as while actively fishing.", "Maine statute Title 12, Chapter 935", False)
add(LOOK, "In Maine law, 'headway speed' means",
    "What does 'headway speed' mean in Maine?",
    "The minimum speed needed to keep steerage and control of the boat while it's moving.", "Maine statute Title 12, Chapter 935", False)
add(LOOK, "In Maine, mooring buoys must be colored white with",
    "What color does my mooring ball have to be in Maine?",
    "White with a single blue horizontal band visible above the waterline.", "Maine Navigational Aids Rules", False)
add(LOOK, "In Maine, boaters must stay at least this far from a diver's flag:",
    "How far do I have to stay from a dive flag in Maine?",
    "At least 100 feet. The flag is red with a white diagonal stripe.", "Maine Navigational Aids Rules", False)
add(LOOK, "On Maine waterways, a white buoy with an orange diamond with a cross inside means",
    "What does a buoy with an orange diamond and a cross mean in Maine?",
    "Boats keep out: all motorboats are excluded from the marked area (e.g., swim area, water intake).", "Maine Navigational Aids Rules", False)
add(LOOK, "On a nautical chart, the abbreviation 'brg' stands for",
    "What does 'brg' mean on a nautical chart?",
    "Bearing.", "NOAA U.S. Chart No. 1", False)

assert len(Q) == 60, len(Q)
for i, q in enumerate(Q, 1):
    q["number"] = i
    q["group"] = "in training (1-50)" if q["in_training"] else "lookup only (51-60)"
out = ROOT / "tests"
out.mkdir(exist_ok=True)
with open(out / "questions.jsonl", "w") as f:
    for q in Q:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")

md = ["# The 60 test questions\n",
      "Held back: these exact questions must never be used in training. Facts for the first 50 come from the pretraining pile; the last 10 only exist in the lookup pile (to show what RAG adds).\n"]
cur = None
for q in Q:
    if q["topic"] != cur:
        cur = q["topic"]
        md.append(f"\n## {cur.title()}: {q['group']}\n")
        md.append("| # | ID | Fill-in (A, B) | Question (C, D) | Answer key | Source |")
        md.append("|---|---|---|---|---|---|")
    md.append(f"| {q['number']} | {q['id']} | {q['fill_in']} ___ | {q['question']} | {q['answer']} | {q['source']} |")
(out / "questions.md").write_text("\n".join(md) + "\n")
print(f"wrote {len(Q)} questions")
