# Falcons team roles

Project 7 · K-mer counting with MPI · 6 members

| Team member | Role | Primary file | Responsibility |
| --- | --- | --- | --- |
| [Omar Mamdouh](roles/Omar-Mamdouh.md) | Team leader and demo integration | `demo.command` | Coordinate the team's changes and run the checkpoint demo on the three course nodes. Show the serial result and the MPI comparison in one run. |
| [Ahmed Ayman](roles/Ahmed-Ayman.md) | Data preparation | `src/fasta.py` | Read the FASTA sequence, validate the input, and document the accession and source of the reference genome. |
| [Ibrahim Osman](roles/Ibrahim-Osman.md) | Serial baseline | `src/serial.py` | Count overlapping k-mers in one process. Return a frequency table that the team can use to verify the MPI result. |
| [Ahmed Eldeep](roles/Ahmed-Eldeep.md) | MPI implementation | `src/mpi_count.py` | Assign each window start to one rank, include the bases needed at chunk boundaries, and merge the local counts. |
| [Ahmed Sherif](roles/Ahmed-Sherif.md) | Correctness testing | `tests/test_correctness.py` | Check hand-counted examples, especially windows that cross a boundary. Compare every frequency in the serial and MPI results. |
| [Marwan Mohamed](roles/Marwan-Mohamed.md) | Performance measurement | `benchmarks/benchmark.py` | Repeat timings with the same input and different rank counts. Report the median runtime and speedup against the serial baseline. |

The paths above are the project’s current files. The MPI implementation and partition tests both use the `chunks` function from the earlier checkpoint script, `count_kmers.py`.

## خطة تسليم الفريق حسب الجدول

| الموعد في ديسمبر 2026 | المطلوب من الفريق | المسؤول عن تجميع التسليم |
|---|---|---|
| الأربعاء 9 (بند السبت 5 بعد إعادة الجدولة) | عرض 5 دقايق في السكشن يشمل هيكل الريبو، بدء الكلاستر، تشغيل النسخة العادية، واختيار الإضافة | عمر يقود الديمو مع أصحاب الأجزاء |
| السبت 12 | نسخة موزعة شغالة ومشاكل محددة للمناقشة في الـclinic | الديب يشغّل MPI وشريف يراجع التطابق، وعمر يجمع الأسئلة |
| الاثنين 14، 11:59 مساءً | الريبو النهائي مجمّد عند التاج v1.0، وفيه لينك فيديو الديمو وملف السلايدز PDF | إبراهيم يجمع السلايدز، عمر يراجع تشغيل الديمو والملفات المنشورة |
| الأربعاء 16 | عرض سكشن 3 في المعمل. كل عضو قادر يشرح النظام كله | الستة، بتنسيق عمر |
| السبت 19 | يوم احتياطي للحالات المذكورة في الجدول، منها العذر أو العطل الفني | عمر يتابع مع المعيد لو احتاج الفريق الموعد الاحتياطي |
| بحد أقصى السبت 26 | نشر بوست LinkedIn وإضافة رابطه في README | أيمن ينسق المنشور وعمر يراجع الرابط. يفضل التاج v1.0 على نسخة 14 ديسمبر |

خطة الفريق الحالية هي عرض الديمو مباشرةً من الريبو. ألغى الفريق مهمة تسجيل الفيديو. بند الرابط في الجدول أعلاه من جدول المادة الأصلي. تأكيد موضوع K-mer وتحديث التسجيل مع المعيد ما زال بند متابعة لعمر.
