# -*- coding: utf-8 -*-
"""
============================================================
ارائه درس هوش مصنوعی
موضوع: رگرسیون برای قیمت مسکن — از خط پایه تا مدل‌های واقعی
دیتاست: California Housing (واقعی، داخلی scikit-learn)
============================================================
این برنامه سه مدل رگرسیون را روی داده واقعی آموزش می‌دهد،
نتایج را مقایسه می‌کند و نمودارهای مربوطه را ذخیره می‌کند.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# تلاش برای ایمپورت XGBoost (اختیاری)
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    print("⚠️  کتابخانه xgboost نصب نیست. برنامه بدون آن ادامه می‌دهد.")
    print("   برای نصب: pip install xgboost\n")


# ============================================================
# ۱. بارگذاری داده واقعی
# ============================================================
print("=" * 60)
print("۱. بارگذاری دیتاست California Housing")
print("=" * 60)

housing = fetch_california_housing(as_frame=True)
df = housing.frame

print(f"ابعاد داده: {df.shape}")
print(f"نام ویژگی‌ها: {housing.feature_names}")
print(f"ستون هدف: {housing.target_names[0]}")
print("\nپنج ردیف اول داده:")
print(df.head())


# ============================================================
# ۲. آماده‌سازی داده
# ============================================================
print("\n" + "=" * 60)
print("۲. آماده‌سازی داده (تقسیم آموزش/تست و استانداردسازی)")
print("=" * 60)

X = df.drop(columns=[housing.target_names[0]])
y = df[housing.target_names[0]]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"تعداد نمونه‌های آموزش: {X_train.shape[0]}")
print(f"تعداد نمونه‌های تست: {X_test.shape[0]}")


# ============================================================
# ۳. تعریف و آموزش مدل‌ها
# ============================================================
print("\n" + "=" * 60)
print("۳. آموزش مدل‌ها")
print("=" * 60)

models = {
    'Linear Regression': LinearRegression(),
    'Random Forest': RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1),
}

if HAS_XGB:
    models['XGBoost'] = XGBRegressor(
        n_estimators=300, learning_rate=0.05, max_depth=4, random_state=42
    )

results = {}

for name, model in models.items():
    print(f"\n--- آموزش {name} ---")

    if name == 'Linear Regression':
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
    else:
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    results[name] = {'MAE': mae, 'RMSE': rmse, 'R²': r2, 'pred': y_pred}

    print(f"  MAE:  {mae:.4f}  (واحد: ۱۰۰,۰۰۰ دلار)")
    print(f"  RMSE: {rmse:.4f}")
    print(f"  R²:   {r2:.4f}")


# ============================================================
# ۴. جدول مقایسه نهایی
# ============================================================
print("\n" + "=" * 60)
print("۴. جدول مقایسه نهایی مدل‌ها")
print("=" * 60)

table = pd.DataFrame({
    name: {'MAE': r['MAE'], 'RMSE': r['RMSE'], 'R²': r['R²']}
    for name, r in results.items()
}).T

print(table.round(4).to_string())

# ذخیره جدول به CSV
table.to_csv('model_comparison.csv', encoding='utf-8-sig')
print("\n✅ جدول در فایل model_comparison.csv ذخیره شد.")


# ============================================================
# ۵. نمودار ۱: مقایسه R² مدل‌ها
# ============================================================
print("\n" + "=" * 60)
print("۵. رسم نمودارها")
print("=" * 60)

plt.figure(figsize=(8, 5))
names = list(results.keys())
r2_values = [results[n]['R²'] for n in names]
colors = ['#4C72B0', '#55A868', '#C44E52'][:len(names)]

bars = plt.bar(names, r2_values, color=colors)
plt.ylabel('R² Score (بالاتر بهتر است)')
plt.title('مقایسه عملکرد مدل‌های رگرسیون\nداده واقعی California Housing')
plt.ylim(0, 1)

for bar, val in zip(bars, r2_values):
    plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.02,
             f'{val:.3f}', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig('chart_r2_comparison.png', dpi=150)
plt.show()
print("✅ نمودار R² در فایل chart_r2_comparison.png ذخیره شد.")


# ============================================================
# ۶. نمودار ۲: واقعی vs پیش‌بینی (برای بهترین مدل)
# ============================================================
best_model_name = max(results, key=lambda k: results[k]['R²'])
best_pred = results[best_model_name]['pred']

plt.figure(figsize=(6, 6))
plt.scatter(y_test, best_pred, alpha=0.4, s=10, color='#4C72B0')
plt.plot([y_test.min(), y_test.max()],
         [y_test.min(), y_test.max()], 'r--', linewidth=1.5)
plt.xlabel('قیمت واقعی (۱۰۰k$)')
plt.ylabel('قیمت پیش‌بینی‌شده (۱۰۰k$)')
plt.title(f'بهترین مدل: {best_model_name}\nواقعی vs پیش‌بینی')
plt.tight_layout()
plt.savefig('chart_actual_vs_pred.png', dpi=150)
plt.show()
print(f"✅ نمودار واقعی/پیش‌بینی در فایل chart_actual_vs_pred.png ذخیره شد.")


# ============================================================
# ۷. نمودار ۳: اهمیت ویژگی‌ها (Random Forest)
# ============================================================
rf_model = models['Random Forest']
importances = rf_model.feature_importances_
indices = np.argsort(importances)

plt.figure(figsize=(8, 5))
plt.barh(range(len(indices)), importances[indices], color='#55A868')
plt.yticks(range(len(indices)), [X.columns[i] for i in indices])
plt.xlabel('اهمیت ویژگی')
plt.title('اهمیت ویژگی‌ها در Random Forest\n(داده واقعی California Housing)')
plt.tight_layout()
plt.savefig('chart_feature_importance.png', dpi=150)
plt.show()
print("✅ نمودار اهمیت ویژگی‌ها در فایل chart_feature_importance.png ذخیره شد.")


# ============================================================
# ۸. جمع‌بندی متنی
# ============================================================
print("\n" + "=" * 60)
print("۸. جمع‌بندی")
print("=" * 60)
print(f"بهترین مدل از نظر R²: {best_model_name}")
print(f"R² بهترین مدل: {results[best_model_name]['R²']:.4f}")
print("\nنکته برای ارائه:")
print("- رگرسیون خطی شفاف است اما دقت کمتری دارد.")
print("- مدل‌های درختی دقت بیشتری دارند اما تفسیرپذیری کمتری دارند.")
print("- انتخاب مدل = معاوضه بین دقت و شفافیت.")
print("\n✅ اجرای برنامه به پایان رسید.")