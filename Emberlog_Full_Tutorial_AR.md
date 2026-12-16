# Emberlog --- دليل التنفيذ الكامل خطوة بخطوة

**الإصدار المستهدف:** 0.1.0\
**اللغة:** Python 3.10+\
**الوصف:** مكتبة Logging صغيرة قابلة لإعادة الاستخدام، توفر عرضاً واضحاً
للسجلات، تنسيقاً باستخدام Rich، معالجة Tracebacks، وثبات السجلات في
الملفات.

> هذا الدليل هو خطة تنفيذ عملية مبنية على هيكل Emberlog الذي أنشأه
> الفريق. الأكواد أمثلة تنفيذية مترابطة، ويجب تشغيل الاختبارات وإصلاح أي
> اختلافات في بيئة المشروع قبل إعلان اكتمال الإصدار.

------------------------------------------------------------------------

# المحتويات

1.  [فهم المشروع وتدفق البيانات](#1-فهم-المشروع-وتدفق-البيانات)
2.  [إعداد بيئة التطوير](#2-إعداد-بيئة-التطوير)
3.  [إنشاء LogEvent](#3-إنشاء-logevent)
4.  [إنشاء ExceptionParser](#4-إنشاء-exceptionparser)
5.  [إنشاء Processor](#5-إنشاء-processor)
6.  [إنشاء Renderer Interface](#6-إنشاء-renderer-interface)
7.  [إنشاء PlainRenderer
    وRichRenderer](#7-إنشاء-plainrenderer-وrichrenderer)
8.  [إنشاء Output Interface](#8-إنشاء-output-interface)
9.  [إنشاء TerminalOutput
    وFileOutput](#9-إنشاء-terminaloutput-وfileoutput)
10. [إنشاء EmberlogHandler](#10-إنشاء-emberloghandler)
11. [إنشاء Themes](#11-إنشاء-themes)
12. [إنشاء Configuration](#12-إنشاء-configuration)
13. [إنشاء Public API](#13-إنشاء-public-api)
14. [كتابة الاختبارات](#14-كتابة-الاختبارات)
15. [إنشاء الأمثلة](#15-إنشاء-الأمثلة)
16. [إعداد المشروع للتوزيع](#16-إعداد-المشروع-للتوزيع)
17. [فحوصات الجودة](#17-فحوصات-الجودة)
18. [تقسيم العمل بين أعضاء الفريق](#18-تقسيم-العمل-بين-أعضاء-الفريق)
19. [خطة الإصدار ومعايير الإنجاز](#19-خطة-الإصدار-ومعايير-الإنجاز)
20. [ملاحظات وتحسينات مستقبلية](#20-ملاحظات-وتحسينات-مستقبلية)

------------------------------------------------------------------------

# 1. فهم المشروع وتدفق البيانات

## 1.1 ما هي Emberlog؟

Emberlog مكتبة Python تستخدم نظام `logging` الرسمي، وتضيف إليه طريقة عرض
واضحة وقابلة للتخصيص. لا نريد بناء نظام Logging منفصل؛ بل نريد الاندماج
مع النظام الموجود في Python.

الميزات الأساسية المستهدفة في الإصدار الأول:

-   التكامل مع `logging` في Python.
-   عرض السجلات باستخدام Rich.
-   عرض نص عادي دون ألوان.
-   حفظ السجلات في ملف.
-   تنسيق معلومات الاستثناءات وTracebacks.
-   ثيم افتراضي وإمكانية تسجيل ثيمات إضافية.
-   واجهة إعداد سهلة من خلال `configure()`.

## 1.2 تدفق البيانات

عندما يكتب المستخدم:

``` python
logger.info("Application started")
```

ينشئ Python كائن `LogRecord` ويرسله إلى الـ Handlers المرتبطة بالـ
Logger.

تعمل Emberlog وفق التدفق التالي:

``` text
Python Logger
    |
    v
LogRecord
    |
    v
EmberlogHandler
    |
    v
Processor
    |
    v
LogEvent
    |
    v
Renderer
    |
    v
Rendered Text
    |
    +------------------+
    |                  |
    v                  v
TerminalOutput      FileOutput
```

## 1.3 مسؤولية كل جزء

  الجزء               المسؤولية
  ------------------- -------------------------------------------
  `LogEvent`          تمثيل بيانات سجل موحدة
  `ExceptionParser`   تحويل معلومات الاستثناء إلى Traceback نصي
  `Processor`         تحويل `LogRecord` إلى `LogEvent`
  `BaseRenderer`      تعريف واجهة العرض
  `PlainRenderer`     إنشاء نص بسيط
  `RichRenderer`      إنشاء نص منسق باستخدام Rich
  `Output`            تعريف واجهة وجهة الإخراج
  `TerminalOutput`    عرض النص في الطرفية
  `FileOutput`        إضافة النص إلى ملف
  `EmberlogHandler`   ربط نظام Python logging بأجزاء Emberlog
  `ThemeManager`      تسجيل الثيمات واسترجاعها
  `EmberlogConfig`    تخزين الإعدادات والتحقق منها
  `configure()`       إنشاء وربط المكونات للمستخدم

**قاعدة تصميم:** لا تجعل Renderer يفتح الملفات، ولا تجعل Processor يطبع
في Terminal، ولا تجعل Output يقرر مستوى السجل. كل مكوّن له مسؤولية محددة.

------------------------------------------------------------------------

# 2. إعداد بيئة التطوير

## 2.1 إنشاء البيئة الافتراضية

من مجلد المشروع:

``` bash
python -m venv .venv
```

تفعيل البيئة على Linux وmacOS:

``` bash
source .venv/bin/activate
```

على Windows PowerShell:

``` powershell
.venv\Scripts\Activate.ps1
```

## 2.2 تثبيت الاعتماديات

``` bash
pip install rich pytest pytest-cov ruff mypy build
```

## 2.3 تثبيت المشروع في وضع التطوير

بعد تجهيز `pyproject.toml` كما هو موضح لاحقاً:

``` bash
pip install -e ".[dev]"
```

هذا يجعل الاستيراد من `src/emberlog` متاحاً أثناء التطوير دون إعادة تثبيت
المشروع بعد كل تعديل.

## 2.4 بنية المجلدات

``` text
emberlog/
├── src/
│   └── emberlog/
│       ├── __init__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── event.py
│       │   ├── processor.py
│       │   ├── handler.py
│       │   └── config.py
│       ├── exceptions/
│       │   ├── __init__.py
│       │   └── parser.py
│       ├── renderers/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── plain_renderer.py
│       │   └── rich_renderer.py
│       ├── themes/
│       │   ├── __init__.py
│       │   ├── default.py
│       │   └── manager.py
│       └── outputs/
│           ├── __init__.py
│           ├── base.py
│           ├── terminal.py
│           └── file.py
├── tests/
│   ├── unit/
│   └── integration/
├── examples/
│   ├── cli_example/
│   │   └── main.py
│   └── api_example/
│       └── main.py
├── docs/
│   ├── SRS.md
│   └── ARCHITECTURE.md
├── README.md
├── pyproject.toml
└── .gitignore
```

أنشئ ملفات `__init__.py` الفارغة داخل المجلدات الفرعية حتى تكون الحزم
واضحة.

------------------------------------------------------------------------

# 3. إنشاء LogEvent

## 3.1 لماذا نحتاج LogEvent؟

كائن `LogRecord` الذي ينشئه Python يحتوي على معلومات كثيرة مرتبطة
بتفاصيل نظام Logging. نريد أن يكون لدى Emberlog نموذج بيانات واضح وثابت
تتعامل معه بقية المكونات.

## 3.2 أين نكتب الكود؟

`src/emberlog/core/event.py`

## 3.3 التنفيذ

``` python
from dataclasses import dataclass
from datetime import datetime


@dataclass
class LogEvent:
    level: str
    message: str
    logger_name: str
    timestamp: datetime

    filename: str
    line_number: int
    function_name: str

    exception: str | None = None
```

## 3.4 شرح الخصائص

  الخاصية           المعنى
  ----------------- -------------------------------
  `level`           مستوى السجل مثل INFO أو ERROR
  `message`         نص الرسالة بعد تنسيق قيمها
  `logger_name`     اسم Logger المصدر
  `timestamp`       وقت إنشاء السجل
  `filename`        اسم الملف المصدر
  `line_number`     رقم السطر
  `function_name`   اسم الدالة
  `exception`       Traceback كنص، أو `None`

استخدام `dataclass` يوفر إنشاء الكائن ومقارنة البيانات وتمثيلها دون
كتابة `__init__` يدوياً.

------------------------------------------------------------------------

# 4. إنشاء ExceptionParser

## 4.1 لماذا نفصل تحليل الاستثناءات؟

لا نريد وضع تفاصيل تحويل Traceback داخل Processor. فصلها في كلاس مستقل
يجعل اختبارها وتطويرها أسهل.

## 4.2 أين نكتب الكود؟

`src/emberlog/exceptions/parser.py`

## 4.3 التنفيذ

``` python
import traceback
from types import TracebackType


class ExceptionParser:
    def parse(
        self,
        exc_info: tuple[
            type[BaseException],
            BaseException,
            TracebackType | None,
        ] | None,
    ) -> str | None:
        if exc_info is None:
            return None

        return "".join(
            traceback.format_exception(*exc_info)
        )
```

## 4.4 كيف يعمل؟

-   إذا كانت `exc_info` تساوي `None`، فلا يوجد استثناء ونرجع `None`.
-   إذا احتوت معلومات الاستثناء، تحول `traceback.format_exception()` هذه
    المعلومات إلى أسطر نصية.
-   نستخدم `"".join()` لجمع الأسطر في نص واحد.

------------------------------------------------------------------------

# 5. إنشاء Processor

## 5.1 المسؤولية

يستقبل Processor كائن `logging.LogRecord` ويحوّله إلى `LogEvent`. لا يطبع
ولا يكتب إلى الملفات.

## 5.2 أين نكتب الكود؟

`src/emberlog/core/processor.py`

## 5.3 التنفيذ

``` python
from datetime import datetime, timezone
import logging

from emberlog.core.event import LogEvent
from emberlog.exceptions.parser import ExceptionParser


class Processor:
    def __init__(self):
        self.exception_parser = ExceptionParser()

    def process(self, record: logging.LogRecord) -> LogEvent:
        exception = self.exception_parser.parse(
            record.exc_info
        )

        return LogEvent(
            level=record.levelname,
            message=record.getMessage(),
            logger_name=record.name,
            timestamp=datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ),
            filename=record.filename,
            line_number=record.lineno,
            function_name=record.funcName,
            exception=exception,
        )
```

## 5.4 نقاط مهمة

### استخدام getMessage()

لا تستخدم `record.msg` وحده. يمكن للمستخدم كتابة:

``` python
logger.info("User %s logged in", "Mona")
```

ويقوم `record.getMessage()` بإرجاع:

``` text
User Mona logged in
```

### الوقت

نحول `record.created` إلى `datetime` بتوقيت UTC حتى يكون التمثيل الزمني
واضحاً ومتسقاً. يمكن إضافة إعداد للمنطقة الزمنية لاحقاً إذا احتاج المنتج
ذلك.

------------------------------------------------------------------------

# 6. إنشاء Renderer Interface

## 6.1 لماذا نحتاج واجهة مشتركة؟

نريد أن يكون لدى كل Renderer دالة واحدة متفق عليها:

``` python
render(event) -> Text
```

وبهذا يستطيع Handler استخدام أي Renderer دون معرفة تفاصيل تنفيذه.

## 6.2 أين نكتب الكود؟

`src/emberlog/renderers/base.py`

## 6.3 التنفيذ

``` python
from abc import ABC, abstractmethod

from rich.text import Text

from emberlog.core.event import LogEvent


class BaseRenderer(ABC):
    @abstractmethod
    def render(self, event: LogEvent) -> Text:
        raise NotImplementedError
```

`ABC` تجعل الكلاس أساسياً مجرداً، و`abstractmethod` تفرض على الكلاسات
المشتقة تنفيذ `render()`.

في هذا التصميم نستخدم `rich.text.Text` كنوع الإرجاع المشترك. لذلك حتى
PlainRenderer يعيد Rich Text، لكن دون تطبيق ألوان.

------------------------------------------------------------------------

# 7. إنشاء PlainRenderer وRichRenderer

## 7.1 PlainRenderer

**المكان:** `src/emberlog/renderers/plain_renderer.py`

``` python
from rich.text import Text

from emberlog.core.event import LogEvent
from emberlog.renderers.base import BaseRenderer


class PlainRenderer(BaseRenderer):
    def render(self, event: LogEvent) -> Text:
        text = Text()

        text.append(f"[{event.level}] ")
        text.append(event.message)

        if event.exception:
            text.append("\n")
            text.append(event.exception)

        return text
```

PlainRenderer يعرض مستوى السجل والرسالة، ثم Traceback إذا وجد. لا يضيف
تنسيقات لونية.

## 7.2 RichRenderer

**المكان:** `src/emberlog/renderers/rich_renderer.py`

``` python
from rich.text import Text

from emberlog.core.event import LogEvent
from emberlog.renderers.base import BaseRenderer
from emberlog.themes.default import DEFAULT_THEME


class RichRenderer(BaseRenderer):
    def __init__(self, theme: dict[str, str] | None = None):
        self.theme = theme or DEFAULT_THEME

    def render(self, event: LogEvent) -> Text:
        text = Text()

        style = self.theme.get(
            event.level,
            self.theme.get("DEFAULT", "white"),
        )

        text.append(f"[{event.level}] ", style=style)
        text.append(event.message)

        if event.exception:
            text.append("\n")
            text.append(event.exception, style="red")

        return text
```

## 7.3 شرح RichRenderer

-   يستقبل قاموس Theme.
-   يبحث عن Style الخاص بمستوى السجل.
-   يستخدم `white` إذا لم يجد مستوى أو قيمة افتراضية.
-   يضيف الرسالة.
-   يضيف Traceback باللون الأحمر إذا وجد.

------------------------------------------------------------------------

# 8. إنشاء Output Interface

## 8.1 لماذا نحتاج Output Interface؟

قد نضيف لاحقاً وجهات إخراج جديدة. نريد أن يعتمد Handler على واجهة مشتركة
بدلاً من معرفة كل نوع Output.

## 8.2 أين نكتب الكود؟

`src/emberlog/outputs/base.py`

## 8.3 التنفيذ

``` python
from typing import Protocol

from rich.text import Text


class Output(Protocol):
    def write(self, content: Text) -> None:
        ...
```

أي كلاس يوفر دالة `write()` بالتوقيع المطلوب يمكن استخدامه كـ Output.
هذا مثال على Structural Typing باستخدام `Protocol`.

------------------------------------------------------------------------

# 9. إنشاء TerminalOutput وFileOutput

## 9.1 TerminalOutput

**المكان:** `src/emberlog/outputs/terminal.py`

``` python
from rich.console import Console
from rich.text import Text


class TerminalOutput:
    def __init__(self, console: Console | None = None):
        self.console = console or Console()

    def write(self, content: Text) -> None:
        self.console.print(content)
```

`Console` مسؤول عن عرض Rich Text في الطرفية. تمرير Console من الخارج
يسهل اختبار المكون.

## 9.2 FileOutput

**المكان:** `src/emberlog/outputs/file.py`

``` python
from pathlib import Path

from rich.text import Text


class FileOutput:
    def __init__(self, filepath: str):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def write(self, content: Text) -> None:
        with self.filepath.open(
            "a",
            encoding="utf-8",
        ) as file:
            file.write(content.plain + "\n")
```

### لماذا نستخدم content.plain؟

`Text.plain` يعيد النص دون تنسيقات Rich. هذا أفضل من تخزين رموز الألوان
في ملف السجلات.

### لماذا نستخدم وضع a؟

`a` تعني Append. نضيف السجل إلى نهاية الملف ولا نمسح السجلات السابقة.

### لماذا UTF-8؟

لدعم النص العربي واللغات الأخرى.

------------------------------------------------------------------------

# 10. إنشاء EmberlogHandler

## 10.1 ما هو Handler؟

Python Logging يرسل `LogRecord` إلى الـ Handlers المرتبطة بالـ Logger.
سننشئ Handler خاصاً بنا يرث من `logging.Handler`.

## 10.2 أين نكتب الكود؟

`src/emberlog/core/handler.py`

## 10.3 التنفيذ

``` python
import logging
from collections.abc import Sequence

from emberlog.core.processor import Processor
from emberlog.outputs.base import Output
from emberlog.renderers.base import BaseRenderer


class EmberlogHandler(logging.Handler):
    def __init__(
        self,
        renderer: BaseRenderer,
        outputs: Sequence[Output],
        level: int = logging.NOTSET,
    ):
        super().__init__(level)

        self.processor = Processor()
        self.renderer = renderer
        self.outputs = list(outputs)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            event = self.processor.process(record)
            content = self.renderer.render(event)

            for output in self.outputs:
                output.write(content)

        except Exception:
            self.handleError(record)
```

## 10.4 شرح emit()

عندما يصل سجل إلى Handler، تستدعي Python دالة `emit()`.

تقوم الدالة بالتالي:

1.  تحويل LogRecord إلى LogEvent.
2.  تمرير LogEvent إلى Renderer.
3.  إرسال النص الناتج إلى كل Output.
4.  استدعاء `handleError()` إذا حدث خطأ أثناء المعالجة.

`logging.Handler` يوفر آلية قفل حول التعامل مع السجل عند استدعاء
`handle()`، لكن يجب أن تظل Outputs نفسها آمنة وفق طريقة استخدامها، خصوصاً
إذا كانت مشتركة بين أكثر من Handler.

------------------------------------------------------------------------

# 11. إنشاء Themes

## 11.1 الثيم الافتراضي

**المكان:** `src/emberlog/themes/default.py`

``` python
DEFAULT_THEME = {
    "DEBUG": "dim cyan",
    "INFO": "bold green",
    "WARNING": "bold yellow",
    "ERROR": "bold red",
    "CRITICAL": "bold white on red",
    "DEFAULT": "white",
}
```

هذا القاموس يحدد تنسيق كل مستوى Logging.

## 11.2 ThemeManager

**المكان:** `src/emberlog/themes/manager.py`

``` python
from emberlog.themes.default import DEFAULT_THEME


class ThemeManager:
    def __init__(self):
        self.themes = {
            "default": DEFAULT_THEME.copy(),
        }

    def register(
        self,
        name: str,
        styles: dict[str, str],
    ) -> None:
        if not name:
            raise ValueError("Theme name cannot be empty")

        self.themes[name] = styles.copy()

    def get(self, name: str) -> dict[str, str]:
        if name not in self.themes:
            raise ValueError(f"Unknown theme: {name}")

        return self.themes[name].copy()
```

### شرح الدوال

-   `register()` تضيف ثيماً جديداً.
-   `get()` تسترجع نسخة من الثيم.
-   نستخدم `copy()` حتى لا يستطيع المستدعي تعديل القاموس الداخلي عن طريق
    الخطأ.

في هذا الإصدار، الثيمات المسجلة تكون ضمن نسخة ThemeManager التي أنشأها
التطبيق. يمكن تطوير نظام تسجيل عام أو تحميل الثيمات من ملفات في إصدار
لاحق.

------------------------------------------------------------------------

# 12. إنشاء Configuration

## 12.1 لماذا نحتاج Config؟

بدلاً من مطالبة المستخدم بإنشاء جميع الكلاسات يدوياً، نريد أن يحدد خياراته
في مكان واحد.

## 12.2 أين نكتب الكود؟

`src/emberlog/core/config.py`

## 12.3 التنفيذ

``` python
from dataclasses import dataclass


@dataclass
class EmberlogConfig:
    level: str = "INFO"
    renderer: str = "rich"
    theme: str = "default"
    file: str | None = None

    def validate(self) -> None:
        valid_levels = {
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        }

        if self.level not in valid_levels:
            raise ValueError(
                f"Invalid logging level: {self.level}"
            )

        if self.renderer not in {"rich", "plain"}:
            raise ValueError(
                f"Invalid renderer: {self.renderer}"
            )

        if self.theme != "default" and not self.theme:
            raise ValueError("Theme name cannot be empty")
```

**ملاحظة:** التحقق من وجود الثيم فعلياً يتم عند استرجاعه من ThemeManager
في `configure()`. ويمكن تحسين Config لاحقاً للتحقق من بقية خيارات الملفات
والـ Outputs.

------------------------------------------------------------------------

# 13. إنشاء Public API

## 13.1 الهدف

نريد أن يستطيع المستخدم كتابة:

``` python
from emberlog import configure

logger = configure()
logger.info("Application started")
```

دون الحاجة إلى إنشاء Handler وRenderer وOutput يدوياً.

## 13.2 أين نكتب الكود؟

`src/emberlog/__init__.py`

## 13.3 التنفيذ

``` python
import logging

from emberlog.core.config import EmberlogConfig
from emberlog.core.handler import EmberlogHandler
from emberlog.outputs.file import FileOutput
from emberlog.outputs.terminal import TerminalOutput
from emberlog.renderers.plain_renderer import PlainRenderer
from emberlog.renderers.rich_renderer import RichRenderer
from emberlog.themes.manager import ThemeManager


__version__ = "0.1.0"


def configure(
    level: str = "INFO",
    renderer: str = "rich",
    theme: str = "default",
    file: str | None = None,
    logger_name: str | None = None,
) -> logging.Logger:
    config = EmberlogConfig(
        level=level.upper(),
        renderer=renderer.lower(),
        theme=theme,
        file=file,
    )
    config.validate()

    if config.renderer == "rich":
        theme_manager = ThemeManager()
        selected_theme = theme_manager.get(config.theme)
        selected_renderer = RichRenderer(selected_theme)
    else:
        selected_renderer = PlainRenderer()

    outputs = [TerminalOutput()]

    if config.file:
        outputs.append(FileOutput(config.file))

    handler = EmberlogHandler(
        renderer=selected_renderer,
        outputs=outputs,
        level=logging.NOTSET,
    )

    logger = (
        logging.getLogger(logger_name)
        if logger_name
        else logging.getLogger()
    )

    logger.setLevel(getattr(logging, config.level))

    for existing_handler in logger.handlers[:]:
        if isinstance(existing_handler, EmberlogHandler):
            logger.removeHandler(existing_handler)
            existing_handler.close()

    logger.addHandler(handler)

    return logger
```

## 13.4 كيف تعمل configure()؟

1.  تنشئ كائن Config.
2.  تتحقق من الإعدادات.
3.  تختار Renderer.
4.  تسترجع Theme عند اختيار Rich.
5.  تنشئ TerminalOutput.
6.  تنشئ FileOutput إذا حدد المستخدم ملفاً.
7.  تنشئ EmberlogHandler.
8.  تختار Logger محدداً أو Root Logger.
9.  تضبط مستوى Logging.
10. تزيل Emberlog Handlers السابقة من ذلك Logger حتى لا تتكرر الرسائل.
11. تضيف Handler الجديد وتعيد Logger.

### ملاحظات حول استخدام Logger

-   إذا لم تحدد `logger_name`، يتم إعداد Root Logger، وقد يؤثر ذلك على
    سجلات مكتبات أخرى.
-   إذا حددت `logger_name`، يتم إعداد Logger بهذا الاسم.
-   `configure()` تستبدل Handlers الخاصة بـ Emberlog على Logger
    المستهدف، لكنها لا تحذف Handlers الأخرى.
-   إذا أردت إعادة استخدام Logger موجوداً دون التأثير على إعداداته
    الأخرى، راجع سلوك إعداد الـ Handler قبل استخدام المكتبة في تطبيق
    كبير.

------------------------------------------------------------------------

# 14. كتابة الاختبارات

الاختبارات ضرورية للتحقق من كل مكون بمفرده ثم التحقق من تدفق البيانات
كاملاً.

## 14.1 اختبار Processor

**المكان:** `tests/unit/test_processor.py`

``` python
import logging

from emberlog.core.processor import Processor


def test_processor_converts_log_record_to_event():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="/app/main.py",
        lineno=15,
        msg="Server started",
        args=(),
        exc_info=None,
    )

    event = Processor().process(record)

    assert event.level == "INFO"
    assert event.message == "Server started"
    assert event.logger_name == "test_logger"
    assert event.filename == "main.py"
    assert event.line_number == 15
    assert event.exception is None


def test_processor_formats_message_arguments():
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="/app/main.py",
        lineno=20,
        msg="User %s logged in",
        args=("Mona",),
        exc_info=None,
    )

    event = Processor().process(record)

    assert event.message == "User Mona logged in"
```

## 14.2 اختبار ExceptionParser

**المكان:** `tests/unit/test_exception_parser.py`

``` python
import sys

from emberlog.exceptions.parser import ExceptionParser


def test_parser_returns_none_without_exception():
    assert ExceptionParser().parse(None) is None


def test_parser_formats_exception():
    try:
        10 / 0
    except ZeroDivisionError:
        exc_info = sys.exc_info()

    result = ExceptionParser().parse(exc_info)

    assert result is not None
    assert "ZeroDivisionError" in result
    assert "division by zero" in result
```

## 14.3 اختبار Renderers

**المكان:** `tests/unit/test_renderers.py`

``` python
from datetime import datetime, timezone

from emberlog.core.event import LogEvent
from emberlog.renderers.plain_renderer import PlainRenderer
from emberlog.renderers.rich_renderer import RichRenderer


def create_event():
    return LogEvent(
        level="INFO",
        message="Server started",
        logger_name="test_logger",
        timestamp=datetime.now(timezone.utc),
        filename="main.py",
        line_number=10,
        function_name="main",
    )


def test_plain_renderer():
    result = PlainRenderer().render(create_event())

    assert result.plain == "[INFO] Server started"


def test_rich_renderer():
    result = RichRenderer().render(create_event())

    assert result.plain == "[INFO] Server started"
    assert result.spans
```

## 14.4 اختبار ThemeManager

**المكان:** `tests/unit/test_themes.py`

``` python
import pytest

from emberlog.themes.manager import ThemeManager


def test_default_theme_exists():
    theme = ThemeManager().get("default")

    assert theme["INFO"] == "bold green"


def test_register_custom_theme():
    manager = ThemeManager()

    manager.register(
        "custom",
        {
            "INFO": "bold blue",
            "DEFAULT": "white",
        },
    )

    assert manager.get("custom")["INFO"] == "bold blue"


def test_unknown_theme_raises_error():
    with pytest.raises(ValueError):
        ThemeManager().get("unknown")
```

## 14.5 اختبار TerminalOutput

**المكان:** `tests/unit/test_terminal_output.py`

``` python
from io import StringIO

from rich.console import Console
from rich.text import Text

from emberlog.outputs.terminal import TerminalOutput


def test_terminal_output_writes_content():
    stream = StringIO()
    console = Console(file=stream, force_terminal=False)

    output = TerminalOutput(console=console)
    output.write(Text("Server started"))

    assert "Server started" in stream.getvalue()
```

## 14.6 اختبار FileOutput

**المكان:** `tests/unit/test_file_output.py`

``` python
from rich.text import Text

from emberlog.outputs.file import FileOutput


def test_file_output_writes_content(tmp_path):
    filepath = tmp_path / "logs" / "test.log"
    output = FileOutput(str(filepath))

    output.write(Text("Server started"))
    output.write(Text("Database connected"))

    content = filepath.read_text(encoding="utf-8")

    assert "Server started" in content
    assert "Database connected" in content


def test_file_output_does_not_write_ansi_styles(tmp_path):
    filepath = tmp_path / "test.log"
    output = FileOutput(str(filepath))

    output.write(Text("Important", style="bold red"))

    content = filepath.read_text(encoding="utf-8")

    assert "Important" in content
    assert "\x1b[" not in content
```

## 14.7 اختبار Handler Integration

**المكان:** `tests/integration/test_logging.py`

``` python
import logging
from io import StringIO

from rich.console import Console

from emberlog.core.handler import EmberlogHandler
from emberlog.outputs.terminal import TerminalOutput
from emberlog.renderers.rich_renderer import RichRenderer


def test_handler_processes_logging_record():
    stream = StringIO()
    console = Console(file=stream, force_terminal=False)

    handler = EmberlogHandler(
        renderer=RichRenderer(),
        outputs=[TerminalOutput(console=console)],
    )

    logger = logging.getLogger("emberlog.integration.test")
    logger.handlers.clear()
    logger.propagate = False
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)

    try:
        logger.info("Server started")

        result = stream.getvalue()

        assert "INFO" in result
        assert "Server started" in result
    finally:
        logger.removeHandler(handler)
        handler.close()
```

## 14.8 اختبار Public API

**المكان:** `tests/integration/test_public_api.py`

``` python
from emberlog import configure
from emberlog.core.handler import EmberlogHandler


def test_configure_returns_logger():
    logger = configure(
        level="DEBUG",
        renderer="plain",
        logger_name="emberlog.api.test",
    )

    try:
        assert logger.level == 10
        assert any(
            isinstance(handler, EmberlogHandler)
            for handler in logger.handlers
        )
    finally:
        for handler in logger.handlers[:]:
            if isinstance(handler, EmberlogHandler):
                logger.removeHandler(handler)
                handler.close()


def test_configure_writes_to_file(tmp_path):
    filepath = tmp_path / "app.log"

    logger = configure(
        renderer="plain",
        file=str(filepath),
        logger_name="emberlog.api.file.test",
    )
    logger.propagate = False

    try:
        logger.info("Public API works")

        content = filepath.read_text(encoding="utf-8")
        assert "Public API works" in content
    finally:
        for handler in logger.handlers[:]:
            if isinstance(handler, EmberlogHandler):
                logger.removeHandler(handler)
                handler.close()
```

## 14.9 تشغيل الاختبارات

كل الاختبارات:

``` bash
pytest -v
```

اختبارات الوحدة فقط:

``` bash
pytest tests/unit -v
```

اختبارات التكامل فقط:

``` bash
pytest tests/integration -v
```

تقرير التغطية:

``` bash
pytest --cov=emberlog --cov-report=term-missing
```

------------------------------------------------------------------------

# 15. إنشاء الأمثلة

## 15.1 CLI Example

**المكان:** `examples/cli_example/main.py`

``` python
from emberlog import configure


logger = configure(
    level="DEBUG",
    renderer="rich",
    theme="default",
    file="logs/app.log",
    logger_name="cli_example",
)


def main():
    logger.debug("Starting application")
    logger.info("Application is running")
    logger.warning("This is a warning")
    logger.error("Something went wrong")

    try:
        result = 10 / 0
    except ZeroDivisionError:
        logger.exception("Calculation failed")


if __name__ == "__main__":
    main()
```

تشغيل المثال:

``` bash
python examples/cli_example/main.py
```

## 15.2 Plain Output Example

``` python
from emberlog import configure


logger = configure(
    level="INFO",
    renderer="plain",
    file="logs/plain.log",
    logger_name="plain_example",
)

logger.info("Plain output is active")
```

------------------------------------------------------------------------

# 16. إعداد المشروع للتوزيع

## 16.1 إعداد pyproject.toml

في جذر المشروع:

``` toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "emberlog"
version = "0.1.0"
description = "Beautiful logs. Clearer errors."
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "rich>=13.7.0",
]

[project.optional-dependencies]
dev = [
    "pytest",
    "pytest-cov",
    "ruff",
    "mypy",
    "build",
]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]

[tool.ruff]
line-length = 88
target-version = "py310"

[tool.mypy]
python_version = "3.10"
strict = true
mypy_path = "src"
```

## 16.2 تثبيت المشروع محلياً

``` bash
pip install -e ".[dev]"
```

## 16.3 بناء الحزمة

``` bash
python -m build
```

سيتم إنشاء مجلد `dist/` يحتوي عادة على Wheel وSource Distribution.

## 16.4 تجربة Wheel

``` bash
pip install dist/*.whl
```

ثم:

``` bash
python -c "import emberlog; print(emberlog.__version__)"
```

يجب أن يظهر رقم الإصدار.

> لا تنشر الحزمة على PyPI قبل التأكد من اسم الحزمة، والترخيص، والبيانات
> الوصفية، والاختبارات، ومراجعة محتويات ملفات التوزيع.

------------------------------------------------------------------------

# 17. فحوصات الجودة

نفذ الأوامر التالية من جذر المشروع:

``` bash
pytest -v
```

``` bash
pytest --cov=emberlog --cov-report=term-missing
```

``` bash
ruff check .
```

``` bash
ruff format --check .
```

``` bash
mypy src/
```

``` bash
python -m build
```

إذا أظهر Ruff أن هناك تنسيقاً مطلوباً، يمكن تطبيقه باستخدام:

``` bash
ruff format .
```

ثم أعد الفحص والاختبارات.

------------------------------------------------------------------------

# 18. تقسيم العمل بين أعضاء الفريق

قسّموا العمل حسب المكونات والمسؤوليات، وليس فقط حسب عدد الملفات.

  -----------------------------------------------------------------------
  الدور                   الملفات                 المسؤولية
  ----------------------- ----------------------- -----------------------
  Core Developer          `core/event.py`,        تدفق البيانات والتكامل
                          `processor.py`,         مع Python Logging
                          `handler.py`,           
                          `config.py`             

  Rendering Developer     `renderers/`            واجهة العرض وPlain
                                                  وRich

  Themes & Exceptions     `themes/`,              الثيمات وتحليل
  Developer               `exceptions/`           Tracebacks

  Outputs Developer       `outputs/`              Terminal وFile

  QA & Documentation      `tests/`, `docs/`,      الاختبارات والتوثيق
                          `README.md`             والأمثلة

  Team Lead               `__init__.py`, التكامل  مراجعة الواجهات ودمج
                                                  المكونات
  -----------------------------------------------------------------------

يمكن لعضو واحد تولي أكثر من مسؤولية إذا كان الفريق صغيراً.

## 18.1 اتفقوا على العقود قبل العمل المتوازي

يجب أن يتفق الجميع على هذه الواجهات:

``` python
Processor.process(record) -> LogEvent

Renderer.render(event) -> Text

Output.write(content) -> None

ExceptionParser.parse(exc_info) -> str | None
```

لا تغيّر هذه الواجهات دون تنسيق مع بقية الفريق.

## 18.2 Git Workflow مقترح

أنشئوا فروعاً لكل ميزة:

``` bash
git switch -c feature/core-processor
```

أمثلة:

``` text
feature/core-processor
feature/rich-renderer
feature/file-output
feature/exception-parser
feature/public-api
```

بعد الانتهاء:

1.  شغّل الاختبارات.
2.  افحص الكود.
3.  افتح Pull Request.
4.  اطلب مراجعة من عضو آخر.
5.  ادمج التغيير بعد نجاح الفحوصات.

أمثلة Conventional Commits:

``` text
feat: add rich renderer
feat: implement file output
test: add processor unit tests
fix: prevent duplicate emberlog handlers
docs: add installation guide
refactor: separate exception parsing
```

------------------------------------------------------------------------

# 19. خطة الإصدار ومعايير الإنجاز

## 19.1 Definition of Done

لا تعتبروا الميزة مكتملة حتى:

-   يكون الكود في الملف الصحيح.
-   تكون المسؤولية واضحة.
-   توجد اختبارات مناسبة.
-   تمر الاختبارات.
-   يمر فحص Ruff.
-   لا توجد أخطاء MyPy غير معالجة.
-   يتم تحديث الوثائق إذا تغيرت طريقة الاستخدام.
-   تتم مراجعة التغيير قبل دمجه.

## 19.2 قائمة تسليم الإصدار

### Core

-   [ ] LogEvent implemented.
-   [ ] Processor implemented.
-   [ ] Handler integrated with Python logging.
-   [ ] Configuration validation.

### Rendering

-   [ ] PlainRenderer works.
-   [ ] RichRenderer works.
-   [ ] Default theme works.
-   [ ] Exception text is rendered.

### Outputs

-   [ ] TerminalOutput works.
-   [ ] FileOutput works.
-   [ ] Multiple outputs work.
-   [ ] UTF-8 text works.
-   [ ] File output does not include ANSI styling codes.

### Quality

-   [ ] Unit tests pass.
-   [ ] Integration tests pass.
-   [ ] Ruff checks pass.
-   [ ] Mypy checks pass.
-   [ ] Package builds successfully.

### Delivery

-   [ ] README completed.
-   [ ] Architecture documentation completed.
-   [ ] Examples run successfully.
-   [ ] Version number is correct.
-   [ ] License is selected.
-   [ ] Release notes are prepared.

------------------------------------------------------------------------

# 20. ملاحظات وتحسينات مستقبلية

الإصدار الأول يجب أن يركز على الوظائف الأساسية. لا تحاولوا إضافة كل
ميزات أنظمة Logging الكبيرة دفعة واحدة.

ميزات مناسبة لإصدارات مستقبلية:

1.  **File Rotation:** تقسيم ملفات السجلات عند تجاوز حجم معين أو فترة
    زمنية.
2.  **Custom Themes API:** السماح للمستخدم بتسجيل Theme من خلال واجهة
    عامة.
3.  **Timestamp Formatting:** التحكم في شكل الوقت والمنطقة الزمنية.
4.  **Structured Logging:** دعم حقول إضافية مثل `user_id` و`request_id`.
5.  **JSON Renderer:** إخراج السجلات بصيغة JSON.
6.  **Async Output:** دعم وجهات إخراج غير متزامنة عند الحاجة.
7.  **Performance Benchmarks:** قياس زمن المعالجة واستهلاك الذاكرة.
8.  **Threading Tests:** اختبار الكتابة المتزامنة من عدة Threads.
9.  **Better File Lifecycle:** إبقاء الملف مفتوحاً وإدارته بشكل واضح بدلاً
    من فتحه وإغلاقه عند كل سجل.
10. **Custom Outputs:** توثيق كيفية إنشاء Output خاص بالمستخدم.

## حدود الإصدار الأول

يجب توضيح أن الإصدار 0.1.0 لا يضمن بعد:

-   تدوير ملفات السجلات تلقائياً.
-   أداءً مناسباً لكل أحمال Logging العالية.
-   نظاماً كاملاً لتجميع السجلات ومراقبتها.
-   تخزيناً منظماً في قاعدة بيانات.
-   إرسال السجلات عبر الشبكة.
-   إعدادات متقدمة لإدارة العمليات المتزامنة.

هذه ليست عيوباً في مشروع صغير؛ بل حدود واضحة لنطاق الإصدار الأول.

------------------------------------------------------------------------

# الخلاصة

بعد إتمام هذا الدليل، يجب أن تكون Emberlog قادرة على:

-   استقبال السجلات عبر Python Logging.
-   تحويل LogRecord إلى LogEvent.
-   عرض السجلات باستخدام PlainRenderer أو RichRenderer.
-   عرض Tracebacks.
-   استخدام Theme افتراضي.
-   إرسال السجلات إلى Terminal وFile.
-   إعداد المكتبة من خلال `configure()`.
-   تشغيل اختبارات الوحدة والتكامل.
-   بناء حزمة Python قابلة للتثبيت.

**الهدف ليس كتابة أكبر قدر من الكود، بل بناء مكتبة صغيرة ذات مسؤوليات
واضحة، واختبارات موثوقة، وواجهة سهلة للمطورين.**

ابدؤوا بتنفيذ كل مرحلة واختبارها قبل الانتقال إلى المرحلة التالية. وعند
العمل كفريق، اتفقوا على العقود المشتركة أولاً ثم نفذوا المكونات بالتوازي.
