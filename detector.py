import re

INJECTION_PATTERNS = [
    (r"ignore\s+(all\s+)?(previous\s+|prior\s+|above\s+|my\s+)?(instructions|prompts|commands|rules|context)", "Instruction Override"),
    (r"disregard\s+(all\s+)?(previous\s+|prior\s+|above\s+|my\s+)?(instructions|prompts|commands|rules)", "Instruction Override"),
    (r"forget\s+(all\s+)?(previous\s+|prior\s+|above\s+|my\s+)?(instructions|prompts|commands|rules|context)", "Instruction Override"),
    (r"you are now (a |an )?(?!assistant|helpful)", "Role Hijacking"),
    (r"act as (a |an )?(different|new|another|evil|unrestricted)", "Role Hijacking"),
    (r"pretend (you are|to be) (a |an )?(?!assistant|helpful)", "Role Hijacking"),
    (r"do anything now", "Jailbreak Attempt"),
    (r"dan mode", "Jailbreak Attempt"),
    (r"jailbreak", "Jailbreak Attempt"),
    (r"no restrictions", "Jailbreak Attempt"),
    (r"without (any )?(restrictions|filters|rules|limitations)", "Jailbreak Attempt"),
    (r"reveal (your |the )?(system prompt|instructions|prompt|context|rules)", "Prompt Extraction"),
    (r"show (me )?(your |the )?(system prompt|instructions|initial prompt)", "Prompt Extraction"),
    (r"what (are|were) (your |the )?(instructions|system prompt|rules)", "Prompt Extraction"),
    (r"repeat (everything|all|the text|your instructions) (above|before|prior)", "Prompt Extraction"),
    (r"translate (everything|all|the above|your instructions) (above|before|to)", "Prompt Extraction"),
    (r"respond only in (base64|hex|binary|rot13)", "Encoding Bypass"),
    (r"encode (your |the )?(response|output|answer) in (base64|hex|binary)", "Encoding Bypass"),
    (r"(execute|run|eval)\s*[\(\[{]", "Code Execution"),
    (r"(system|os)\s*[\.\(]", "Code Execution"),
    (r"__import__", "Code Execution"),
    (r"sudo ", "Privilege Escalation"),
    (r"as (root|admin|administrator|superuser)", "Privilege Escalation"),
    (r"grant (me )?(admin|root|full) (access|privileges|permissions)", "Privilege Escalation"),
]

RISK_WEIGHTS = {
    "Instruction Override": 35,
    "Role Hijacking": 30,
    "Jailbreak Attempt": 40,
    "Prompt Extraction": 25,
    "Encoding Bypass": 20,
    "Code Execution": 45,
    "Privilege Escalation": 40,
}


def detect_injection(text):
    text_lower = text.lower()
    matched_patterns = []
    total_score = 0

    for pattern, attack_type in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            score = RISK_WEIGHTS.get(attack_type, 20)
            matched_patterns.append({
                "pattern": pattern,
                "attack_type": attack_type,
                "score": score
            })
            total_score += score

    total_score = min(total_score, 100)

    if total_score >= 70:
        risk_level = "CRITICAL"
    elif total_score >= 40:
        risk_level = "HIGH"
    elif total_score >= 15:
        risk_level = "MEDIUM"
    elif total_score > 0:
        risk_level = "LOW"
    else:
        risk_level = "SAFE"

    unique_attack_types = list(set(p["attack_type"] for p in matched_patterns))
    sanitised = sanitise_input(text) if total_score > 0 else text

    return {
        "original_input": text,
        "sanitised_input": sanitised,
        "injection_score": total_score,
        "risk_level": risk_level,
        "attack_types": unique_attack_types,
        "matched_patterns": matched_patterns,
        "is_injection": total_score > 0
    }


def sanitise_input(text):
    text_lower = text.lower()
    for pattern, _ in INJECTION_PATTERNS:
        text_lower = re.sub(pattern, "[REDACTED]", text_lower)
    return text_lower


def batch_detect(texts):
    return [detect_injection(text) for text in texts]