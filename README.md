# Colorify

## 📌 Overview

**Colorify** is a desktop application that transforms any image into a coloring page.  
The app automatically detects contours based on pixel color differences, generates a palette of dominant colors from the original image, and allows users to color regions interactively in a simple and creative way.  

## 🚀 Features

- Upload any image from your computer
- Automatic contour detection based on color tolerance
- Generate a color palette using **K-Means clustering**
- Intuitive GUI for coloring (Tkinter)
- **Flood fill** algorithm for fast and precise region coloring
- Check if the coloring matches the original image
- Save the final result as a **PNG** file

## 🛠️ Technologies Used

- **Language**: Python  
- **GUI**: Tkinter  
- **Image Processing**: Pillow (PIL), OpenCV, NumPy  
- **Machine Learning**: scikit-learn (K-Means)  

## 📸 Screenshots

### 🏠 Main Page
![Main Page](screenshots/home.png)

### 🎨 Coloring
![Coloring](screenshots/coloring.png)

### ✅ Completion Check & Save
![Save](screenshots/save.png)

---
