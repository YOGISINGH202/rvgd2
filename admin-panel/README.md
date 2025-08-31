# Rajasthan Voice Tour Guide - Admin Panel

Admin dashboard for managing the Rajasthan Voice Tour Guide application.

## Features

- User management
- POI (Points of Interest) management
- Gem management
- Event calendar
- Analytics dashboard
- Notification system
- System settings
- Safety monitoring

## Tech Stack

- React 18
- Material-UI (MUI)
- Vite
- React Router
- Axios

## Getting Started

### Prerequisites

- Node.js 16+
- npm or yarn

### Installation

1. Navigate to the admin panel directory:
   ```bash
   cd admin-panel
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

### Development

Start the development server:
```bash
npm run dev
```

The admin panel will be available at `http://localhost:3001`

### Build

Build for production:
```bash
npm run build
```

Preview the production build:
```bash
npm run preview
```

## Environment Variables

Create a `.env` file in the root of the admin-panel directory:

```
VITE_API_URL=http://localhost:8000/api/v1
```

## Folder Structure

```
admin-panel/
├── public/
├── src/
│   ├── components/
│   ├── context/
│   ├── pages/
│   ├── services/
│   ├── App.jsx
│   └── main.jsx
├── .env
├── package.json
└── vite.config.js
```