module.exports = {
  drawRoom(ctx, room) {
    // floor
    ctx.fillStyle = "#2a3550";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    // walls
    ctx.strokeStyle = "#9fb3d1";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    // room name near the top inside the room
    ctx.fillStyle = "#e8eefc";
    ctx.font = "bold 40px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 20);
  },

  drawCorridor(ctx, c) {
    ctx.fillStyle = "#1e2a40";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#5d7196";
    ctx.lineWidth = 4;
    ctx.strokeRect(c.x, c.y, c.w, c.h);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 6 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // legs
    ctx.fillStyle = color;
    ctx.fillRect(-22 + legSwing * 0.3, 20 + bob * 0.2, 14, 16);
    ctx.fillRect(8 - legSwing * 0.3, 20 - bob * 0.2, 14, 16);
    // body
    ctx.beginPath();
    ctx.arc(0, bob * 0.3, 40, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.lineWidth = 4;
    ctx.strokeStyle = "#0b0f1a";
    ctx.stroke();
    // visor, on the facing side
    ctx.beginPath();
    ctx.ellipse(facing * 14, -8 + bob * 0.3, 18, 11, 0, 0, Math.PI * 2);
    ctx.fillStyle = "#bfe6ff";
    ctx.fill();
  },

  drawBody(ctx, color) {
    ctx.beginPath();
    ctx.ellipse(0, 18, 46, 20, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.lineWidth = 4;
    ctx.strokeStyle = "#0b0f1a";
    ctx.stroke();
    // bone mark
    ctx.fillStyle = "#e8eefc";
    ctx.fillRect(-30, 8, 14, 6);
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 110, h = 14, y = -80;
    ctx.fillStyle = "#0b0f1a";
    ctx.fillRect(-w / 2 - 3, y - 3, w + 6, h + 6);
    ctx.fillStyle = "#3a4a66";
    ctx.fillRect(-w / 2, y, w, h);
    ctx.fillStyle = "#6ee07a";
    ctx.fillRect(-w / 2, y, w * p, h);
  },

  drawVotes(ctx, count) {
    const spacing = 18;
    const startX = -((count - 1) * spacing) / 2;
    for (let i = 0; i < count; i++) {
      const x = startX + i * spacing;
      ctx.beginPath();
      ctx.arc(x, -110, 7, 0, Math.PI * 2);
      ctx.fillStyle = "#ff4d4d";
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = "#0b0f1a";
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(4, size / 5);
    ctx.strokeStyle = "#0b0f1a";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
