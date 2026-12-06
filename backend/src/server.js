import 'dotenv/config';
import TokenManager from './security/token-manager.js';
import server from './server/index.js';

TokenManager.assertConfiguration();

const port = process.env.PORT;
const host = process.env.HOST;

server.listen(port, () => {
  console.log(`Server running at http://${host}:${port}`);
});