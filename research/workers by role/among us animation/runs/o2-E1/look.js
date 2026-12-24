module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = "#1d2433";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#5b6b8a";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = "#8fa3c7";
    ctx.font = "bold 44px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 50);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#151b28";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#3a4560";
    ctx.lineWidth = 4;
    ctx.strokeRect(c.x + 2, c.y + 2, c.w - 4, c.h - 4);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#0b0e14";
    ctx.lineWidth = 3;
    ctx.stroke();
    // visor, placed toward facing direction
    ctx.fillStyle = "#bfe6ff";
    ctx.beginPath();
    ctx.ellipse(facing * 12, bob - 8, 18, 11, 0, 0, Math.PI * 2);
    ctx.fill();
    // little legs suggestion
    ctx.strokeStyle = color;
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-12, bob + 28);
    ctx.lineTo(-12 + legSwing * 0.3, bob + 38);
    ctx.moveTo(12, bob + 28);
    ctx.lineTo(12 - legSwing * 0.3, bob + 38);
    ctx.stroke();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.9;
    ctx.beginPath();
    ctx.ellipse(0, 10, 44, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#0b0e14";
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = "#bfe6ff";
    ctx.beginPath();
    ctx.ellipse(-20, 4, 10, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 120, h = 14, x = -60, y = -100;
    ctx.save();
    ctx.fillStyle = "#0b0e14";
    ctx.fillRect(x - 3, y - 3, w + 6, h + 6);
    ctx.fillStyle = "#3a4560";
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = "#6fe07a";
    ctx.fillRect(x, y, w * p, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    for (let i = 0; i < count; i++) {
      const cx = -((count - 1) * 14) + i * 28;
      const cy = -100;
      ctx.fillStyle = "#ff4d4d";
      ctx.strokeStyle = "#0b0e14";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(cx, cy, 10, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = "#0b0e14";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
