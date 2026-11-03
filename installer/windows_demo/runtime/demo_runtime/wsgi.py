"""ES: WSGI local con estáticos y multimedia para la demostración Windows.

EN: Local WSGI application with static and media files for the Windows demo.
"""

from __future__ import annotations

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo_runtime.settings")

from django.conf import settings  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402
from whitenoise import WhiteNoise  # noqa: E402

# Auto-refresh lets newly uploaded demo media become available without a restart.
# Auto-refresh permite servir multimedia demo nueva sin reiniciar la aplicación.
application = WhiteNoise(get_wsgi_application(), autorefresh=True)
application.add_files(settings.STATIC_ROOT, prefix=settings.STATIC_URL)
application.add_files(settings.MEDIA_ROOT, prefix=settings.MEDIA_URL)
