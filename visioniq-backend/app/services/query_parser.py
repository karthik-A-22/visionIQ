import re
from dataclasses import dataclass, field

# The 80 things the standard YOLO model can recognise.
COCO_LABELS = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
    "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
    "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
    "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
    "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
    "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
    "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier",
    "toothbrush",
]  # fmt: skip

# Everyday words people use -> the label YOLO would use.
ALIASES = {
    "people": "person", "man": "person", "men": "person", "woman": "person",
    "women": "person", "child": "person", "children": "person", "kid": "person",
    "someone": "person", "somebody": "person", "human": "person", "pedestrian": "person",
    "guy": "person", "vehicle": "car", "automobile": "car", "bike": "bicycle",
    "motorbike": "motorcycle", "plane": "airplane", "puppy": "dog", "kitten": "cat",
    "phone": "cell phone", "smartphone": "cell phone", "television": "tv", "sofa": "couch",
    "table": "dining table", "plant": "potted plant", "fridge": "refrigerator",
    "glass": "wine glass",
}  # fmt: skip

VOCABULARY: dict[str, str] = {label: label for label in COCO_LABELS} | ALIASES
MAX_PHRASE_WORDS = 3

START_WORDS = {"enter", "enters", "entering", "entered", "appear", "appears", "appearing",
               "arrive", "arrives", "arriving", "come", "comes"}  # fmt: skip
END_WORDS = {"leave", "leaves", "leaving", "left", "exit", "exits", "exiting",
             "disappear", "disappears", "depart", "departs"}  # fmt: skip
STOP_WORDS = {
    "when", "does", "do", "did", "is", "are", "was", "were", "a", "an", "the", "find",
    "show", "me", "moment", "moments", "where", "there", "in", "on", "at", "of", "to", "for",
    "and", "or", "with", "any", "all", "scene", "scenes", "video", "frame", "frames", "time",
    "times", "room", "see", "can", "i", "you", "what", "which", "happen", "happens",
    "contain", "contains", "containing", "has", "have", "having", "include", "includes",
    "it", "that", "this", "s",
}  # fmt: skip


@dataclass
class ParsedQuery:
    labels: list[str]
    moment: str = "start"  # "start" = when it appears, "end" = when it leaves
    ignored_terms: list[str] = field(default_factory=list)


def _lookup(phrase: str) -> str | None:
    """Find a label for a phrase, also trying it without a plural 's' / 'es'."""
    for candidate in (phrase, phrase.removesuffix("s"), phrase.removesuffix("es")):
        if candidate in VOCABULARY:
            return VOCABULARY[candidate]
    return None


def parse_query(query: str) -> ParsedQuery:
    tokens = re.findall(r"[a-z']+", query.lower())
    parsed = ParsedQuery(labels=[])

    i = 0
    while i < len(tokens):
        # Try the longest phrase first, so "cell phone" wins over "cell".
        for size in range(min(MAX_PHRASE_WORDS, len(tokens) - i), 0, -1):
            label = _lookup(" ".join(tokens[i : i + size]))
            if label:
                if label not in parsed.labels:
                    parsed.labels.append(label)
                i += size
                break
        else:  # no phrase matched: is it a verb, a filler word, or something we can't search?
            word = tokens[i]
            if word in END_WORDS:
                parsed.moment = "end"
            elif word not in START_WORDS | STOP_WORDS and word not in parsed.ignored_terms:
                parsed.ignored_terms.append(word)
            i += 1
    return parsed