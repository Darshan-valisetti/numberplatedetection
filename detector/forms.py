from django import forms
from .models import PlateRecord
import os
from PIL import Image


class PlateUploadForm(forms.ModelForm):
    class Meta:
        model = PlateRecord
        fields = ['image']
        widgets = {
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
                'id': 'id_image',
            })
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError("No image file was uploaded.")

        # Validate file size (10 MB limit)
        max_size = 10 * 1024 * 1024  # 10MB
        if image.size > max_size:
            raise forms.ValidationError("Image file size must be less than 10MB.")

        # Validate file extension
        ext = os.path.splitext(image.name)[1].lower()
        valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        if ext not in valid_extensions:
            raise forms.ValidationError("Unsupported file format. Please upload JPG, JPEG, PNG, BMP, TIFF, or WEBP.")

        # Validate image integrity using Pillow
        try:
            # Re-verify image file
            img = Image.open(image)
            img.verify()
        except Exception:
            raise forms.ValidationError("Invalid or corrupted image file.")

        return image

