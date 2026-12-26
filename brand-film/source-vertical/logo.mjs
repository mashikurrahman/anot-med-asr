import {createCanvas,loadImage} from '@napi-rs/canvas'; import fs from 'fs';
const im=await loadImage(process.argv[2]); const c=createCanvas(1376,600),x=c.getContext('2d'); x.fillStyle='#fff';x.fillRect(0,0,1376,600); x.drawImage(im,0,0,1376,600); fs.writeFileSync('out/logo.png',c.toBuffer('image/png'));
