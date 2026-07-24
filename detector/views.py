import os
import cv2
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .forms import PlateUploadForm
from .models import PlateRecord
from .plate_detector import detect_number_plate


def home_view(request):
    error_message = None
    if request.method == 'POST':
        form = PlateUploadForm(request.POST, request.FILES)
        if form.is_valid():
            instance = form.save(commit=False)
            uploaded_image = request.FILES['image']
            
            # Save instance temporarily to obtain ID
            instance.save()
            
            try:
                # Call CV plate detector pipeline
                plate_number, confidence, cropped_img = detect_number_plate(uploaded_image)
                
                instance.plate_number = plate_number
                instance.confidence = confidence
                instance.save()
                
                # Save cropped license plate area if detected
                if cropped_img is not None:
                    cropped_dir = os.path.join(settings.MEDIA_ROOT, 'cropped')
                    os.makedirs(cropped_dir, exist_ok=True)
                    cropped_filename = f"cropped_{instance.id}.png"
                    cropped_path = os.path.join(cropped_dir, cropped_filename)
                    cv2.imwrite(cropped_path, cropped_img)
                    
                return redirect('result_view', pk=instance.pk)
                
            except Exception as e:
                # Clean up database entry and show error details on the page
                instance.delete()
                error_message = str(e)
                form.add_error('image', "OCR Processing Error: Please verify server configuration.")
    else:
        form = PlateUploadForm()
        
    recent_scans = PlateRecord.objects.all().order_by('-created_at')[:5]
    
    return render(request, 'home.html', {
        'form': form,
        'recent_scans': recent_scans,
        'ocr_error': error_message
    })


def result_view(request, pk):
    record = get_object_or_404(PlateRecord, pk=pk)
    
    # Check if a cropped image file exists on disk
    cropped_filename = f"cropped_{record.id}.png"
    cropped_relative_path = os.path.join('cropped', cropped_filename)
    cropped_absolute_path = os.path.join(settings.MEDIA_ROOT, cropped_relative_path)
    
    cropped_url = None
    if os.path.exists(cropped_absolute_path):
        cropped_url = os.path.join(settings.MEDIA_URL, cropped_relative_path).replace('\\', '/')
        
    return render(request, 'result.html', {
        'record': record,
        'cropped_url': cropped_url
    })
