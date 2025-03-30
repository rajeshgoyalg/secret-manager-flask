# Secret Manager

A web application for managing secrets and environment variables with GitHub authentication.

## Features

- GitHub OAuth authentication
- User management with role-based access
- Secret management with environment support
- Modern UI with Tailwind CSS

## Setup

1. Clone the repository
2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and fill in your configuration:
   ```bash
   cp .env.example .env
   ```
5. Set up GitHub OAuth:
   - Go to GitHub Developer Settings
   - Create a new OAuth App
   - Set the callback URL to `http://localhost:5000/github-callback`
   - Copy the Client ID and Client Secret to your `.env` file

## Running the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`.
