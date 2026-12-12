from .templatetags.language import tr
import uuid
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def safe_image(file):
    if not file or not hasattr(file, "content_type"):
        return file
    try:
        if file.size > 5242880:
            raise ValueError
        im = Image.open(file, formats=["JPEG", "PNG"])
        if im.width * im.height > 12000000:
            raise ValueError
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((2000, 2000))
        buf = BytesIO()
        im.save(buf, "JPEG", quality=90)
        return ContentFile(buf.getvalue(), name=uuid.uuid4().hex + ".jpg")
    except Exception:
        raise ValidationError(tr("Use JPEG or PNG up to 5 MB and 12 MP."))
