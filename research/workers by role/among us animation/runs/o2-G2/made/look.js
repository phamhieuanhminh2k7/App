module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    // floor
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    // walls
    ctx.strokeStyle = "#8fa3b8";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    // name
    ctx.fillStyle = "#dfe8f1";
    ctx.font = "bold 40px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#34465a";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 6 : 0;
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    // visor
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(facing * 12, bob - 8, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    // legs when walking
    if (walking) {
      ctx.fillStyle = color;
      const swing = Math.sin(phase * 12) * 10;
      ctx.fillRect(-18 + swing, 28, 12, 14);
      ctx.fillRect(6 - swing, 28, 12, 14);
    }
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 46, 26, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(-22, -6, 12, 8, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    ctx.save();
    const w = 120;
    const h = 14;
    const x = -w / 2;
    const y = -70;
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = "#222";
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = "#6dd46d";
    ctx.fillRect(x, y, w * p, h);
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = "#ff5a5a";
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 22;
      ctx.beginPath();
      ctx.arc(x, -62, 8, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const pad = 16;
    const w = ctx.measureText(text).width + pad * 2;
    const h = size * 1.4;
    ctx.fillStyle = "rgba(0,0,0,0.65)";
    ctx.fillRect(x - w / 2, y - h / 2, w, h);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
