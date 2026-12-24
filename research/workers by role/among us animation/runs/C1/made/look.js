module.exports = {
  drawRoom(ctx, room) {
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#8fa3b8";
    ctx.lineWidth = 12;
    ctx.strokeRect(room.x + 6, room.y + 6, room.w - 12, room.h - 12);
    ctx.fillStyle = "#dfe8f1";
    ctx.font = "bold 56px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
  },

  drawCorridor(ctx, c) {
    ctx.fillStyle = "#222f3d";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#5d7086";
    ctx.lineWidth = 6;
    ctx.strokeRect(c.x + 3, c.y + 3, c.w - 6, c.h - 6);
  },

  drawCrew(ctx, color, phase, facing) {
    // body: circle of radius 40 centred on origin
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    // visor, slight bob while walking, mirrored by facing
    const bob = phase > 0 ? Math.sin(phase * 10) * 2 : 0;
    ctx.fillStyle = "#bfe6ff";
    ctx.beginPath();
    ctx.ellipse(facing * 12, -8 + bob, 16, 9, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawBody(ctx, color) {
    // flat body lying on the floor, fits inside radius 40
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 24, 0, 0, Math.PI * 2);
    ctx.fill();
    // two x-shaped eyes marks
    ctx.strokeStyle = "#1a1a1a";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-18, -8); ctx.lineTo(-10, 0);
    ctx.moveTo(-10, -8); ctx.lineTo(-18, 0);
    ctx.moveTo(10, -8); ctx.lineTo(18, 0);
    ctx.moveTo(18, -8); ctx.lineTo(10, 0);
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = "#000000";
    ctx.fillRect(-40, -58, 80, 10);
    ctx.fillStyle = "#4cff7a";
    ctx.fillRect(-40, -58, 80 * p, 10);
  },

  drawVotes(ctx, count) {
    ctx.fillStyle = "#ffd400";
    const spacing = 14;
    const start = -((count - 1) * spacing) / 2;
    for (let i = 0; i < count; i++) {
      ctx.fillRect(start + i * spacing - 4, -66, 8, 8);
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const w = ctx.measureText(text).width;
    const padX = size * 0.4;
    const padY = size * 0.3;
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.fillRect(x - w / 2 - padX, y - size / 2 - padY, w + padX * 2, size + padY * 2);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
