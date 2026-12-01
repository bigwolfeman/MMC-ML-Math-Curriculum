"""
Transition and reasoning phrase banks.

Provides varied connective phrases for mathematical reasoning and proof steps.
"""

from typing import List, Dict

__all__ = [
    "THEREFORE",
    "SINCE",
    "OBSERVE",
    "BY_THEOREM",
    "BY_DEFINITION",
    "LET",
    "SUPPOSE",
    "CONSIDER",
    "CONCLUDE",
    "STEP_INTRO",
    "TRANSITION_BANKS",
]

# Conclusion transition phrases
THEREFORE: List[str] = [
    "Therefore",
    "So",
    "Thus",
    "Hence",
    "This gives us",
    "Which means",
    "Consequently",
    "It follows that",
    "As a result",
    "We get",
    "This yields",
    "From this we obtain",
]

# Causal reasoning phrases
SINCE: List[str] = [
    "Since",
    "Because",
    "As",
    "Given that",
    "Knowing that",
    "Due to the fact that",
    "Seeing that",
    "In view of",
    "Recognizing that",
    "Noting that",
    "Based on",
    "From the fact that",
]

# Observation introduction phrases
OBSERVE: List[str] = [
    "Note that",
    "Observe that",
    "Notice that",
    "See that",
    "We can see that",
    "Recognizing that",
    "It is clear that",
    "We notice that",
    "Looking at this",
    "Upon inspection",
    "We observe",
    "It can be seen that",
]

# Theorem/rule citation phrases
BY_THEOREM: List[str] = [
    "By",
    "Using",
    "From",
    "Applying",
    "According to",
    "By virtue of",
    "Through",
    "Via",
    "Employing",
    "Utilizing",
    "Making use of",
    "With the help of",
]

# Definition citation phrases
BY_DEFINITION: List[str] = [
    "By definition",
    "By the definition of",
    "As defined",
    "According to the definition",
    "From the definition",
    "By what we mean by",
    "As per the definition",
    "Following the definition of",
    "Using the definition",
    "Applying the definition of",
]

# Variable introduction phrases
LET: List[str] = [
    "Let",
    "Define",
    "Set",
    "Denote",
    "Call",
    "Label",
    "Assign",
    "Take",
    "Suppose we have",
    "Consider",
]

# Hypothesis introduction phrases
SUPPOSE: List[str] = [
    "Suppose",
    "Assume",
    "Let us assume",
    "Imagine",
    "Consider the case where",
    "Given",
    "If we assume",
    "Presuming that",
    "Hypothetically",
    "Taking",
]

# Focus introduction phrases
CONSIDER: List[str] = [
    "Consider",
    "Look at",
    "Examine",
    "Focus on",
    "Turn to",
    "Let us consider",
    "We now consider",
    "Looking at",
    "Turning our attention to",
    "Analyzing",
]

# Conclusion phrases
CONCLUDE: List[str] = [
    "We conclude that",
    "This shows that",
    "This proves that",
    "We have shown that",
    "This demonstrates that",
    "It follows that",
    "This establishes that",
    "We can conclude",
    "The conclusion is",
    "Finally, we see that",
]

# Step introduction phrases
STEP_INTRO: List[str] = [
    "First",
    "Next",
    "Then",
    "Now",
    "Subsequently",
    "Following this",
    "After that",
    "Continuing",
    "Moving on",
    "Proceeding",
]

# Combined dictionary for easy access
TRANSITION_BANKS: Dict[str, List[str]] = {
    "THEREFORE": THEREFORE,
    "SINCE": SINCE,
    "OBSERVE": OBSERVE,
    "BY_THEOREM": BY_THEOREM,
    "BY_DEFINITION": BY_DEFINITION,
    "LET": LET,
    "SUPPOSE": SUPPOSE,
    "CONSIDER": CONSIDER,
    "CONCLUDE": CONCLUDE,
    "STEP_INTRO": STEP_INTRO,
}
