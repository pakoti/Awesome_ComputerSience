import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# داده‌های جمعیت ایران (بر حسب میلیون نفر)
years = np.arange(1950, 2021, 10)
population = [16.0, 25.8, 33.7, 49.4, 60.4, 80.2, 83.9]  # مقادیر تقریبی

# ایجاد DataFrame
df = pd.DataFrame({'Year': years, 'Population (Millions)': population})

# رسم نمودار خطی
plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)  # 1 ردیف، 2 ستون، قسمت اول
plt.plot(df['Year'], df['Population (Millions)'], marker='o', color='b', linestyle='-')
plt.title('Growth of Iran Population (Line Plot)')
plt.xlabel('Year')
plt.ylabel('Population (Millions)')
plt.grid(True)

# رسم هیستوگرام
plt.subplot(1, 2, 2)  # 1 ردیف، 2 ستون، قسمت دوم
plt.bar(df['Year'], df['Population (Millions)'], color='g', width=5)
plt.title('Growth of Iran Population (Histogram)')
plt.xlabel('Year')
plt.ylabel('Population (Millions)')
plt.grid(True)

plt.tight_layout()
plt.show()