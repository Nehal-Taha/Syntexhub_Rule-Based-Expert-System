import time

# Symptoms Data
symptom_keywords = {
    # Respiratory
    "fever": ["fever", "high temperature", "temperature", "feverish", "chills", "sweating"],
    "cough": ["cough", "coughing", "dry cough", "productive cough", "hacking"],
    "sore_throat": ["sore throat", "throat pain", "pain swallowing", "scratchy throat"],
    "shortness_of_breath": ["shortness of breath", "breathing difficulty", "breathless", "dyspnea"],
    
    # Neurological / General
    "headache": ["headache", "migraine", "head pain", "throbbing head", "pressure in head", "head hurts"],
    "fatigue": ["tired", "fatigue", "exhausted", "lethargy", "weakness", "no energy"],
    "dizziness": ["dizzy", "lightheaded", "vertigo", "spinning sensation"],
    
    # Gastrointestinal
    "nausea": ["nausea", "feeling sick", "upset stomach", "queasy"],
    "stomach_pain": ["stomach pain", "abdominal pain", "cramps", "belly ache", "stomach hurts"],
    "diarrhea": ["diarrhea", "loose stools", "frequent bathroom trips"],
    
    # Physical/Skin
    "rash": ["rash", "red spots", "skin spots", "itchy skin", "hives"],
    "joint_pain": ["joint pain", "aching joints", "stiff joints", "body aches"],
    "chest_pain": ["chest pain", "pressure in chest", "tightness in chest"]
}

# Rules
rules = [
    # Level 0: Common Illnesses
    {"if": {"fever", "cough", "sore_throat"}, "then": "Common Cold", "level": 0, 
     "recommendations": ["rest", "stay hydrated", "gargle salt water"]},
    
    {"if": {"fever", "cough", "fatigue", "joint_pain"}, "then": "Influenza (Flu)", "level": 0, 
     "recommendations": ["rest", "fluids", "over-the-counter pain relief"]},
    
    {"if": {"headache", "fatigue", "nausea"}, "then": "Migraine", "level": 0, 
     "recommendations": ["dark room", "rest", "avoid caffeine/screens"]},
    
    {"if": {"stomach_pain", "nausea", "diarrhea"}, "then": "Gastroenteritis", "level": 0, 
     "recommendations": ["bland diet (BRAT)", "electrolyte drinks", "rest"]},

    # Level 1: Requires Medical Attention 
    {"if": {"fever", "rash", "sore_throat"}, "then": "Scarlet Fever", "level": 1, 
     "recommendations": ["see a doctor for antibiotics"]},
    
    {"if": {"shortness_of_breath", "chest_pain"}, "then": "Cardiac/Respiratory Distress", "level": 1, 
     "recommendations": ["seek emergency medical care immediately"]},
    
    {"if": {"fever", "headache", "stiff_joints"}, "then": "Possible Meningitis", "level": 1, 
     "recommendations": ["emergency medical evaluation required"]},
    
    {"if": {"fever", "rash"}, "then": "Measles", "level": 1, 
     "recommendations": ["isolate and contact a healthcare provider"]}
]

def type_text(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()

def detect_symptoms(user_text):
    detected = set()
    text = user_text.lower()
    for symptom, keywords in symptom_keywords.items():
        for kw in keywords:
            if kw in text:
                detected.add(symptom)
    return detected

def ask_yes_no(question):
    while True:
        ans = input(question + " (yes/no): ").strip().lower()
        if ans in {"yes", "no", "y", "n"}:
            return ans in {"yes", "y"}
        print("Please answer 'yes' or 'no'.")

def verify_symptoms(detected):
    verified = set()
    for symptom in detected:
        if ask_yes_no(f"You mentioned {symptom}. Can you confirm you have this?"):
            verified.add(symptom)
    return verified


def forward_chaining(verified):
    inferred = []
    log = []

    current_facts = set(verified)
    denied_facts = set()
    asked_symptoms = set(current_facts)

    new_info = True
    while new_info:
        new_info = False
        for rule in rules:
            rule_if = set(rule["if"])
            rule_then = rule["then"].lower()

            # Skip if we already diagnosed this or if a requirement was already denied
            if rule_then in current_facts or (rule_if & denied_facts):
                continue

            # Only consider this rule if the user has AT LEAST ONE symptom from it.
            # This prevents asking about 'fever' if the user only mentioned 'headache'.
            if not (rule_if & current_facts):
                continue

            missing = rule_if - current_facts
            
            # Ask only for symptoms in this specific relevant rule
            for symptom in list(missing):
                if symptom in asked_symptoms or symptom in denied_facts:
                    continue
                
                asked_symptoms.add(symptom)
                if ask_yes_no(f"Do you also have {symptom}?"):
                    current_facts.add(symptom)
                    new_info = True
                else:
                    denied_facts.add(symptom)
                    new_info = True
            
            # Re-check if the rule is now fully satisfied
            if rule_if.issubset(current_facts):
                inferred.append((rule_then, rule["level"], rule["recommendations"]))
                log.append(f"Inferred '{rule_then}' from {list(rule_if)}")
                current_facts.add(rule_then)
                new_info = True

    return inferred, log


def main():
    type_text("Welcome to the Health Expert System!")
    name = input("Please enter your name: ")
    user_input = input("Please describe your symptoms: ")

    detected = detect_symptoms(user_input)
    if not detected:
        type_text("No symptoms detected. Please describe your symptoms more clearly.")
        return

    verified = verify_symptoms(detected)
    if not verified:
        type_text("No symptoms confirmed. Unable to provide diagnosis.")
        return

    diagnoses, log = forward_chaining(verified)

    type_text("\n-- Reasoning Log ---")
    if log:
        for step in log:
            type_text("- " + step)
    else:
        type_text("No inference steps taken. [due to few data options]")

    type_text("\n--- Diagnoses & Recommendations ---")
    if diagnoses:
        # Check if any level 1 diagnoses exist
        level_1_diags = [d for d in diagnoses if d[1] == 1]

        if level_1_diags:
            # Only show the first level 1 diagnosis (or you could loop if you want)
            diag, level, recommendations = level_1_diags[0]
            message = f"Dear {name}, sadly you need to visit a doctor as soon as possible, right now we can't help you with your illness."
            type_text(message, delay=0.04)
        else:
            # Only level 0 diagnoses remain
            for diag, level, recommendations in diagnoses:
                rec_text = ", ".join(recommendations[:3])  # show up to first 3
                message = f"Don't worry {name}, you're diagnosed with {diag}, you should just {rec_text}, and you'll be feeling well soon."
                type_text(message, delay=0.04)
    else:
        type_text("No diagnosis could be inferred.")

if __name__ == "__main__":
    main()