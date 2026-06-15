import pandas as pd
from sklearn.neighbors import NearestNeighbors

# ---------------- LOAD DATA ----------------
data = pd.read_csv("dataset/scholarships.csv")

# ---------------- CLEAN DATA ----------------
data['CGPA'] = pd.to_numeric(data['CGPA'], errors='coerce')
data['Income'] = pd.to_numeric(data['Income'], errors='coerce')

data = data.dropna()

# ---------------- SAFETY CHECK ----------------
if len(data) == 0:
    raise Exception("Dataset is empty. Please check scholarships.csv")

# ---------------- FEATURES ----------------
X = data[['CGPA', 'Income']]

# ---------------- MODEL ----------------
k = min(5, len(data))
model = NearestNeighbors(n_neighbors=k)
model.fit(X)


# ---------------- RECOMMEND FUNCTION ----------------
def recommend_scholarships(cgpa, income):

    # Safety check for input
    if cgpa is None or income is None:
        return []

    user = [[float(cgpa), float(income)]]

    distances, indices = model.kneighbors(user)

    results = []

    for i in indices[0]:

        scholarship = data.iloc[i].to_dict()

        # ---------------- MATCH SCORE ----------------
        cgpa_score = max(0, 100 - abs(cgpa - scholarship['CGPA']) * 20)
        income_score = max(0, 100 - abs(income - scholarship['Income']) / 10000)

        match_score = int((cgpa_score * 0.6) + (income_score * 0.4))

        scholarship["MatchScore"] = match_score

        results.append(scholarship)

    # ---------------- SORT RESULTS ----------------
    results = sorted(results, key=lambda x: x["MatchScore"], reverse=True)

    return results