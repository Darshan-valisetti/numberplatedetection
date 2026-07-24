from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from unittest.mock import patch
from .models import PlateRecord
from .forms import PlateUploadForm
from .plate_detector import detect_number_plate


class PlateRecordTestCase(TestCase):
    @patch('pytesseract.image_to_data')
    def test_plate_detector_pipeline(self, mock_image_to_data):
        # Mock pytesseract output for testing
        mock_image_to_data.return_value = {
            'text': ['', '', 'CA-42-AB-9988', ''],
            'conf': [-1, -1, 95.5, -1]
        }
        
        from io import BytesIO
        from PIL import Image as PILImage
        img_temp = PILImage.new('RGB', (100, 100), color='white')
        img_io = BytesIO()
        img_temp.save(img_io, format='PNG')
        image_content = img_io.getvalue()
        uploaded_file = SimpleUploadedFile("test_car.png", image_content, content_type="image/png")
        
        # Test detection logic returns results
        plate_number, confidence, cropped_img = detect_number_plate(uploaded_file)
        self.assertEqual(plate_number, "CA-42-AB-9988")
        self.assertEqual(confidence, 95.5)

    def test_upload_form(self):
        # Invalid form with no data
        form = PlateUploadForm(data={})
        self.assertFalse(form.is_valid())
        
        # Valid form with simulated file
        from io import BytesIO
        from PIL import Image as PILImage
        img_temp = PILImage.new('RGB', (100, 100), color='white')
        img_io = BytesIO()
        img_temp.save(img_io, format='PNG')
        image_content = img_io.getvalue()
        file_data = {'image': SimpleUploadedFile("car.png", image_content, content_type="image/png")}
        form = PlateUploadForm(files=file_data)
        self.assertTrue(form.is_valid())
