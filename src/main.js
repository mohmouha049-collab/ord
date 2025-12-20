const { app, BrowserWindow, shell } = require('electron');

const APP_ORIGIN = 'https://demo.dentisapp.com';
const APP_URL = `${APP_ORIGIN}/`;

function createMainWindow() {
  const window = new BrowserWindow({
    width: 1280,
    height: 800,
    title: 'Dentisapp Desktop',
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      sandbox: true
    }
  });

  window.loadURL(APP_URL);

  window.webContents.setWindowOpenHandler((details) => {
    shell.openExternal(details.url);
    return { action: 'deny' };
  });

  window.webContents.on('will-navigate', (event, url) => {
    if (!url.startsWith(APP_ORIGIN)) {
      event.preventDefault();
      shell.openExternal(url);
    }
  });
}

app.whenReady().then(() => {
  createMainWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createMainWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});
