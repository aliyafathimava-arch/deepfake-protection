from flask import Flask, render_template, request, send_file
import os
import cv2
import numpy as np

app = Flask(__name__)

# Use absolute paths to ensure folders are always found
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
PROTECTED_FOLDER = os.path.join(BASE_DIR, 'protected')

# Create folders automatically if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROTECTED_FOLDER, exist_ok=True)

def apply_protection(input_path, output_path):
    """Applies a digital cloak (Gaussian noise) to disrupt AI scanning"""
    # Read the image
    img = cv2.imread(input_path)
    if img is None:
        return False
    
    # Generate random adversarial noise
    # We use a scale of 5 to keep it invisible to humans but messy for AI
    noise = np.random.normal(0, 5, img.shape)
    protected_img = np.clip(img + noise, 0, 255).astype(np.uint8)
    
    # Save the processed image
    cv2.imwrite(output_path, protected_img)
    return True

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/protect', methods=['POST'])
def protect():
    if 'image' not in request.files:
        return "No image uploaded", 400
    
    file = request.files['image']
    if file.filename == '':
        return "No file selected", 400

    if file:
        filename = file.filename
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        output_filename = "protected_" + filename
        output_path = os.path.join(PROTECTED_FOLDER, output_filename)
        
        # Save original file
        file.save(input_path)
        
        # Apply the 'Adversarial Shield'
        if apply_protection(input_path, output_path):
            return send_file(output_path, as_attachment=True)
        else:
            return "Processing Error: Could not read image", 500

if __name__ == '__main__':
    app.run(debug=True)