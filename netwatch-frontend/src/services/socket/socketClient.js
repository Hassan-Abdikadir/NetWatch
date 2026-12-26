import { io } from 'socket.io-client';
import { appConfig } from '../../config/appConfig';

let socket = null;

export function connectSocket(token) {
  if (socket?.connected) return socket;
  socket = io(appConfig.socketUrl, {
    auth: { token },
    transports: ['websocket', 'polling'],
  });
  return socket;
}

export function disconnectSocket() {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
}

export function getSocket() {
  return socket;
}
