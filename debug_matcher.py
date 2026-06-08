import json
import os
import math

def get_levenshtein(s1, s2):
    if s1 == s2:
        return 0
    len1 = len(s1)
    len2 = len(s2)
    if len1 == 0:
        return len2
    if len2 == 0:
        return len1

    prev_row = list(range(len2 + 1))
    curr_row = [0] * (len2 + 1)

    for i in range(1, len1 + 1):
        curr_row[0] = i
        for j in range(1, len2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            curr_row[j] = min(
                curr_row[j - 1] + 1,       # Insertion
                prev_row[j] + 1,           # Deletion
                prev_row[j - 1] + cost     # Substitution
            )
        prev_row = list(curr_row)
    return curr_row[len2]

def get_levenshtein_similarity(s1, s2):
    dist = get_levenshtein(s1, s2)
    max_len = max(len(s1), len(s2))
    return 1.0 if max_len == 0 else 1.0 - dist / max_len

def get_jaro_winkler(s1, s2):
    if not s1 or not s2:
        return 0.0
    s1 = s1.strip().lower()
    s2 = s2.strip().lower()
    if s1 == s2:
        return 1.0

    len1 = len(s1)
    len2 = len(s2)

    match_window = max(0, math.floor(max(len1, len2) / 2) - 1)
    matches1 = [False] * len1
    matches2 = [False] * len2

    matches = 0
    for i in range(len1):
        start = max(0, i - match_window)
        end = min(len2 - 1, i + match_window)
        for j in range(start, end + 1):
            if not matches2[j] and s1[i] == s2[j]:
                matches1[i] = True
                matches2[j] = True
                matches += 1
                break

    if matches == 0:
        return 0.0

    transpositions = 0
    k = 0
    for i in range(len1):
        if matches1[i]:
            while k < len2 and not matches2[k]:
                k += 1
            if k < len2 and s1[i] != s2[k]:
                transpositions += 1
            k += 1

    jaro = (matches / len1 + matches / len2 + (matches - transpositions / 2) / matches) / 3.0

    prefix = 0
    max_prefix = min(4, min(len1, len2))
    for i in range(max_prefix):
        if s1[i] == s2[i]:
            prefix += 1
        else:
            break

    return jaro + prefix * 0.1 * (1.0 - jaro)

def calculate_similarity(str1, str2):
    if not str1 or not str2:
        return 0.0
    s1 = str1.strip().lower()
    s2 = str2.strip().lower()

    if s1 == s2:
        return 1.0

    jw = get_jaro_winkler(s1, s2)
    if jw < 0.5:
        return jw

    lev = get_levenshtein_similarity(s1, s2)
    return (jw * 0.75) + (lev * 0.25)

def main():
    # Read standards
    with open('standardservicenames_fixed.txt', 'r', encoding='utf-8') as f:
        standards = [line.strip() for line in f if line.strip()]

    print(f"Loaded {len(standards)} standards.")

    # Read samplekanhaservices.json
    with open('samplekanhaservices.json', 'r', encoding='utf-8') as f:
        raw_text = f.read()

    print(f"Loaded samplekanhaservices.json, length: {len(raw_text)}")

    # Parse
    clean_text = raw_text.strip()
    parsed = []
    if clean_text.startswith('[') and clean_text.endswith(']'):
        parsed = json.loads(clean_text)
    else:
        # replace consecutive objects
        import re
        wrapped = '[' + re.sub(r'}\s*{', '},{', clean_text) + ']'
        parsed = json.loads(wrapped)

    print(f"Parsed {len(parsed)} services from file.")

    # Run match
    standard_service_map = {s.lower(): s for s in standards}
    fuzzy_threshold = 0.80

    print("Starting match process...")
    results = []
    for idx, item in enumerate(parsed):
        original_name = str(item.get('service', '')).strip()
        if not original_name:
            results.append({
                'index': idx,
                'originalName': '[EMPTY]',
                'standardizedName': '[EMPTY]',
                'matchScore': 0.0,
                'matchType': 'NOMATCH'
            })
            continue

        lower_original = original_name.lower()
        if lower_original in standard_service_map:
            results.append({
                'index': idx,
                'originalName': original_name,
                'standardizedName': standard_service_map[lower_original],
                'matchScore': 1.0,
                'matchType': 'EXACT'
            })
            continue

        best_match_name = ""
        max_score = 0.0
        for std_name in standards:
            score = calculate_similarity(original_name, std_name)
            if score > max_score:
                max_score = score
                best_match_name = std_name

        is_fuzzy_match = max_score >= fuzzy_threshold
        results.append({
            'index': idx,
            'originalName': original_name,
            'standardizedName': best_match_name if is_fuzzy_match else original_name,
            'matchScore': round(max_score, 4),
            'matchType': 'FUZZY' if is_fuzzy_match else 'NOMATCH'
        })

    print(f"Successfully processed all {len(results)} items!")
    print(f"Sample output: {results[0] if results else 'No results'}")

if __name__ == '__main__':
    main()
