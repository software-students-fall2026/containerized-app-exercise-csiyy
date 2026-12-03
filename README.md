[![Web App CI](https://github.com/software-students-fall2026/containerized-app-exercise-csiyy/actions/workflows/web-app-tests.yml/badge.svg?branch=main)](https://github.com/software-students-fall2026/containerized-app-exercise-csiyy/actions/workflows/web-app-tests.yml)

[![ML Client CI](https://github.com/software-students-fall2026/containerized-app-exercise-csiyy/actions/workflows/mle-tests.yml/badge.svg?branch=main)](https://github.com/software-students-fall2026/containerized-app-exercise-csiyy/actions/workflows/mle-tests.yml)

![Lint-free](https://github.com/software-students-fall2026/containerized-app-exercise-csiyy/actions/workflows/lint.yml/badge.svg)

# Containerized App Exercise

# Description
We created a webcam capture dashboard that uses the user's camera to capture a picture of their choice. The app will then analyze the photo and extract the top 5 colors that are shown from the photo and present it to the user. 

# Team
- [Yasmine Ksiyer](https://github.com/yasminek27)
- [Sofia Matari](https://github.com/sofia-matari)
- [Yazid Alhamed](https://github.com/Dizay-53)
- [Coco Ke](https://github.com/LefeiKe)
- [Isha Zaheer](https://github.com/izz04)

# Containers
The web app has 3 containers that work together to get the app running:
- **Machine Learning Client**: A python based worker that monitors the database for recent uploaded photos, process the image and then identifies the colors from the image. It then will store the results.
- **Web App**: This is the Flask based interface that users see and use to allow their camera access for photos to be captured. It is also where they can view the color analysis results. 
- **MongoDB Database**: A database using MongoDB that stores the images and their metadata along with the color analysis results.

# Prior to Configuration
**Make Sure**:
- [***Docker Desktop***](https://www.docker.com/products/docker-desktop/) is installed on your device
- You have [***Git***](https://git-scm.com/install/) 
- A ***webcam***
- **Python 3** is installed on your device

# Instructions to Configure
1. Clone the repository
```bash
git clone https://github.com/software-students-fall2026/containerized-app-exercise-csiyy.git
```
2. Move into the directory
```bash
cd containerized-app-exercise-csiyy
```
3. Open Docker Desktop to have it running
4. Generate a Flask secret key to securely manage sessions and display registration success and error messages.
```bash
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
```
The secret key must be set in each new terminal session before running Docker Compose commands. Do not commit your secret key to GitHub.

5. Compose the containers and build the application
```bash
docker compose up --build -d
```
6. To create an account and start using the app, go to http://localhost:5001/login.

# Instructions for the Webapp
1. Go to http://localhost:5001/login in your web browser
2. If you are a new user, click **Create an account** and register with a username and password
3. Enter your username and password and click **Log In**
4. Once logged in, click the **Enable Camera** button
5. A popup will appear requesting camera permissions. Click **Allow** to grant access and start the webcam
6. Hold whatever object you would like to analyze up to the camera and click **Take Photo**
7. Review the captured picture and choose to either proceed or retake the photo
8. Once you proceed, the machine learning client will analyze the picture
9. A waiting screen will appear while the image is being analyzed
10. Once the analysis is complete, a results screen will display the top 5 colors detected in your image
11. Click on any of the displayed colors to copy its hexcode to your clipboard
12. Click **View Saved Colors** to view all of your previously detected colors
13. Click on any of your saved colors to copy its hexcode to your clipboard
14. Click the **Back to Webcam** button to return to the webcam page and repeat the process

# Database
Our app uses **MongoDB 8.0** for the images, the images metadata, color analysis results, and registered user accounts. We have split our database into 3 collections:

| Collection | Purpose |
|---|---|---|
| `photos` | stores uploaded photos and their status |
| `colors` | stores the top 5 colors analyzed from the photos | 
| `users` | stores registered usernames, emails, and securely hashed passwords |

The machine learning client will montior the photos collecton for new images. Once that happens and an image is being processed, the color analysis results get stored in the colors collection. 

MongoDB runs in its own Docker container using the official MongoDB image from Docker Hub. A Docker named volume called mongo-data provides persistent database storage.

# Environment Variables 
| Variable | Value | Purpose |
|---|---|---|
| `MONGO_URI` | `mongodb://mongodb:27017/` | MongoDB connection address |
| `MONGO_DB` | `webcam_color_dashboard` | Name of the database |
| `SECRET_KEY` | Randomly generated key | Secures Flask sessions and enables flash messages |

# Workflows
We used 3 workflows to build and test the application:
| Workflow | File | Purpose |
|---|---|---|
| Web App CI | `web-app-tests.yml` | Builds and tests the Flask web application. |
| ML Client CI | `mle-tests.yml` | Builds and tests the machine-learning client. |
| Linting | `lint.yml` | Checks Python code formatting and code quality using Black and Pylint. |

# To stop the app
To stop the running containers:
```bash
docker compose down
```