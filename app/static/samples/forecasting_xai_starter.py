import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("student_risk_cohort.csv")
# BUG TO FIX: Notice 'post_exam_withdrawal_form_id' leaks future dropout outcome!
leaky_cols = ["student_id", "campus_zone", "final_dropout_flag"]
X = df[["attendance_wk4_pct", "lab_submissions_wk4", "hostel_resident"]]
y = df["final_dropout_flag"]
pipe = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression())])
pipe.fit(X, y)
print("Honest model coefficients:", pipe.named_steps["clf"].coef_)
