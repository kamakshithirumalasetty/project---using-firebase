# Hostel Booking System using Firebase

A Flask-based web application for managing hostel room bookings with Firebase integration.

## Features

- User registration and authentication
- Room booking system
- Admin dashboard for room management

- Firebase Firestore database integration
- Firebase Storage for file management

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd "Hostel booking system using fire base"
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Variables Setup

1. Copy the template file:
   ```bash
   copy env_template.txt .env
   ```

2. Edit the `.env` file and add your Firebase credentials:

   **Firebase Configuration:**
   - Get these from your Firebase Console → Project Settings → General → Your Apps
   ```
   FIREBASE_API_KEY=your-api-key-here
   FIREBASE_AUTH_DOMAIN=your-project-id.firebaseapp.com
   FIREBASE_PROJECT_ID=your-project-id
   FIREBASE_STORAGE_BUCKET=your-project-id.appspot.com
   FIREBASE_MESSAGING_SENDER_ID=your-sender-id
   FIREBASE_APP_ID=your-app-id
   FIREBASE_MEASUREMENT_ID=your-measurement-id
   FIREBASE_DATABASE_URL=
   ```

   **Firebase Admin SDK Service Account:**
   - Get these from Firebase Console → Project Settings → Service Accounts → Generate New Private Key
   ```
   FIREBASE_TYPE=service_account
   FIREBASE_PRIVATE_KEY_ID=your-private-key-id
   FIREBASE_PRIVATE_KEY="-----BEGIN PRIVATE KEY-----\nYour private key here\n-----END PRIVATE KEY-----\n"
   FIREBASE_CLIENT_EMAIL=your-service-account-email
   FIREBASE_CLIENT_ID=your-client-id
   FIREBASE_AUTH_URI=https://accounts.google.com/o/oauth2/auth
   FIREBASE_TOKEN_URI=https://oauth2.googleapis.com/token
   FIREBASE_AUTH_PROVIDER_X509_CERT_URL=https://www.googleapis.com/oauth2/v1/certs
   FIREBASE_CLIENT_X509_CERT_URL=your-cert-url
   ```

   **Flask Configuration:**
   ```
   FLASK_SECRET_KEY=your-secret-key-here-change-this-in-production
   ```

### 4. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Admin Access

- **Username:** admin
- **Password:** 123456

## Security Notes

- Never commit your `.env` file to version control
- The `.gitignore` file is configured to exclude sensitive files
- Change the admin password in production
- Use strong, unique passwords for all accounts

## Firebase Setup

1. Create a new Firebase project
2. Enable Authentication (Email/Password)
3. Create a Firestore database
4. Enable Storage
5. Generate service account credentials
6. Add your web app to the project

## File Structure

```
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── .env                  # Environment variables (create from template)
├── .gitignore           # Git ignore rules
├── env_template.txt     # Environment variables template
├── README.md            # This file
├── templates/           # HTML templates
│   ├── homepage.html
│   ├── login.html
│   ├── signup.html
│   ├── user_dashboard.html
│   ├── admin_dashboard.html
│   └── ...

```

## Troubleshooting

### GitHub Push Protection Error

If you encounter the "Push cannot contain secrets" error:

1. **Remove the commit with secrets:**
   ```bash
   git reset --soft HEAD~1
   ```

2. **Create your `.env` file with the template**

3. **Add and commit the updated files:**
   ```bash
   git add .
   git commit -m "Remove hardcoded credentials and use environment variables"
   ```

4. **Push to GitHub:**
   ```bash
   git push -u origin main
   ```

### Common Issues

- **ModuleNotFoundError:** Make sure all dependencies are installed with `pip install -r requirements.txt`
- **Firebase connection errors:** Verify your Firebase credentials in the `.env` file


## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

