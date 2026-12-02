// Define task globally before routing; no tracking is started without explicit consent.
import * as TaskManager from 'expo-task-manager';
import { sendJSON } from './api';
export const BG_GPS_TASK = 'EMOGO_CONSENTED_GPS';
TaskManager.defineTask(BG_GPS_TASK, async ({data,error}) => {
  if (error || !data?.locations?.length) return;
  // Background tasks cannot guarantee delivery if offline; the user can always
  // submit a manual foreground sample. No silent collection is initiated.
  for (const loc of data.locations.slice(-1)) {
    try {await sendJSON('gps',{latitude:loc.coords.latitude,longitude:loc.coords.longitude,accuracy_m:Math.max(0,loc.coords.accuracy||0),source:'background',participant_id:'demo'});} catch(e){console.warn('Background GPS upload failed:',e.message)}
  }
});
