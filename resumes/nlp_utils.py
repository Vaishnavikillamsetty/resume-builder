# resumes/nlp_utils.py
import spacy
from collections import Counter
import string

# Load the spaCy model once when the module is loaded
try:
    nlp = spacy.load("en_core_web_sm")
    print("spaCy model loaded successfully.")
except OSError:
    print("spaCy model 'en_core_web_sm' not found. Please run:")
    print("python -m spacy download en_core_web_sm")
    # Handle the error appropriately in a real app (e.g., disable NLP features)
    nlp = None

def extract_keywords_from_text(text, num_keywords=15):
    """
    Extracts potential keywords (nouns, proper nouns, adjectives) from text.
    This is a very basic approach.
    """
    if not nlp or not text:
        return []

    doc = nlp(text.lower()) # Process text with spaCy
    keywords = []
    pos_tags_to_include = {'NOUN', 'PROPN', 'ADJ'}
    punctuation = string.punctuation + '\n' # Characters to filter out

    for token in doc:
        if (not token.is_stop and
            not token.is_punct and
            token.pos_ in pos_tags_to_include and
            token.lemma_ not in punctuation and
            len(token.lemma_) > 2): # Basic filtering
             keywords.append(token.lemma_)

    # Count frequency and return the most common ones
    keyword_counts = Counter(keywords)
    return [keyword for keyword, count in keyword_counts.most_common(num_keywords)]

def find_matching_skills(job_keywords, user_skills_queryset):
    """
    Finds which of the user's skills match the extracted job keywords.
    """
    user_skill_names = {skill.name.lower().strip() for skill in user_skills_queryset}
    job_keyword_set = {keyword.lower().strip() for keyword in job_keywords}

    # Simple exact match (can be improved with fuzzy matching)
    matches = user_skill_names.intersection(job_keyword_set)
    missing = job_keyword_set - user_skill_names

    return list(matches), list(missing)

# Example Usage (can test this file directly)
if __name__ == '__main__':
    sample_job_desc = """
    Seeking a Python Developer with experience in Django, Flask, and REST APIs.
    Must have strong skills in software development, SQL databases (PostgreSQL preferred),
    and cloud platforms like AWS. Familiarity with Docker and CI/CD is a plus.
    Good communication skills required.
    """
    keywords = extract_keywords_from_text(sample_job_desc)
    print("Extracted Keywords:", keywords)

    # Simulate user skills
    class MockSkill:
        def __init__(self, name):
            self.name = name
    user_skills = [MockSkill("Python"), MockSkill("Django"), MockSkill("AWS"), MockSkill("Communication")]

    matched, missing = find_matching_skills(keywords, user_skills)
    print("\nMatching User Skills:", matched)
    print("Missing Suggested Skills:", missing)