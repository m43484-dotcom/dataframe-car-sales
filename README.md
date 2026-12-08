# Car Sales Analysis

مشروع تحليل بيانات مبيعات السيارات مبني على بيانات سوق السيارات، مع نسختين مرجعيتين من دفاتر التحليل الأصلية ومسار برمجي قابل لإعادة التشغيل.

## الهيكل

```text
data/
  raw/                  نسخة CSV الأصلية
  processed/            بيانات منقاة جاهزة للتحليل
notebooks/              دفاتر المصدر الأصلية
src/analyze_car_sales.py  مسار التحليل والتنظيف وإنشاء المخرجات
outputs/
  charts/               الرسوم البيانية
  reports/              ملخصات CSV وبيانات جودة البيانات
tests/                  اختبارات المشروع
```

## التشغيل

```powershell
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe src\\analyze_car_sales.py
```

## ما ينفذه المشروع

- قراءة البيانات الخام وفحص الأعمدة والقيم المفقودة
- إزالة السطور المكررة
- توحيد القيم النصية والأرقام
- ملء حجم المحرك حسب متوسط طراز الشركة، ثم بالقيمة العامة عند الحاجة
- تصنيف محرك القيادة بالقيمة `UnSpecified`
- استبدال أسعار الصفر بالقيمة الوسيطة
- تصنيف المسافة إلى فئتي `high mileage` و`low mileage`
- إنشاء نظرة عامة رقمية، ملخصات الأسعار، ومؤشرات جودة البيانات
- حفظ الرسوم في مجلد `outputs/charts`

## الدفاتر

- `notebooks/Car_sales_analysis.ipynb`: التحليل الأصلي
- `notebooks/ydata-profiling.ipynb`: تجربة ydata-profiling الأصلية
