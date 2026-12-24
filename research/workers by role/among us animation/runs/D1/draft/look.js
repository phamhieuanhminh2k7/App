module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = "#2a3550";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#8fa3c7";
    ctx.lineWidth = 12;
    ctx.strokeRect(room.x + 6, room.y + 6, room.w - 12, room.h - 12);
    ctx.fillStyle = "#c9d6ee";
    ctx.font = "bold 64px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#1c2438";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#5d6e91";
    ctx.lineWidth = 6;
    ctx.strokeRect(c.x + 3, c.y + 3, c.w - 6, c.h - 6);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 6 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#101010";
    ctx.lineWidth = 4;
    ctx.stroke();
    // visor
    ctx.fillStyle = "#bfe6ff";
    ctx.beginPath();
    ctx.ellipse(facing * 14, -8 + bob * 0.2, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    // legs
    ctx.strokeStyle = color;
    ctx.lineWidth = 0;
    ctx.fillStyle = color;
    ctx.fillRect(-22, 26, 14, 14 + legSwing * 0.3);
    ctx.fillRect(8, 26, 14, 14 - legSwing * 0.3);
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 46, 26, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#101010";
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.fillStyle = "#101010";
    ctx.beginPath();
    ctx.ellipse(0, 4, 8, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    ctx.save();
    const p = Math.max(0, Math.min(1, progress));
    const w = 110, h = 14, y = -76;
    ctx.fillStyle = "#222222";
    ctx.fillRect(-w / 2, y, w, h);
    ctx.fillStyle = "#6fe38a";
    ctx.fillRect(-w / 2, y, w * p, h);
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 3;
    ctx.strokeRect(-w / 2, y, w, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    const y = -70;
    const gap = 26;
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * gap;
      ctx.fillStyle = "#ff4d4d";
      ctx.beginPath();
      ctx.arc(x, y, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#101010";
      ctx.lineWidth = 2;
      ctx.stroke();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = "#000000";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
