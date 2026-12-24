module.exports = {
  drawRoom(ctx, room) {
    const { x, y, w, h, name } = room;
    // floor
    ctx.fillStyle = "#2b3140";
    ctx.fillRect(x, y, w, h);
    // grid pattern
    ctx.strokeStyle = "#343b4d";
    ctx.lineWidth = 2;
    for (let gx = x + 60; gx < x + w; gx += 60) {
      ctx.beginPath();
      ctx.moveTo(gx, y);
      ctx.lineTo(gx, y + h);
      ctx.stroke();
    }
    for (let gy = y + 60; gy < y + h; gy += 60) {
      ctx.beginPath();
      ctx.moveTo(x, gy);
      ctx.lineTo(x + w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#8a93a8";
    ctx.lineWidth = 10;
    ctx.strokeRect(x, y, w, h);
    // name
    ctx.fillStyle = "#c9d1e3";
    ctx.font = "bold 44px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + h / 2 - 150);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#222836";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#596177";
    ctx.lineWidth = 6;
    ctx.strokeRect(x, y, w, h);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 10) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 10) * 12 : 0;
    // legs
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(-12 + legSwing * 0.3, 30 + bob * 0.3, 9, 14, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(12 - legSwing * 0.3, 30 - bob * 0.3, 9, 14, 0, 0, Math.PI * 2);
    ctx.fill();
    // body
    ctx.beginPath();
    ctx.arc(0, bob * 0.5, 40, 0, Math.PI * 2);
    ctx.fill();
    // visor
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(facing * 14, bob * 0.5 - 8, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    // outline
    ctx.strokeStyle = "#111";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(0, bob * 0.5, 40, 0, Math.PI * 2);
    ctx.stroke();
  },

  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 52, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#111";
    ctx.lineWidth = 3;
    ctx.stroke();
    // bone-like marks
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(30, 4, 10, 6, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 120;
    const h = 16;
    const x = -w / 2;
    const y = -80;
    ctx.fillStyle = "#333";
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = "#5fd36b";
    ctx.fillRect(x, y, w * p, h);
    ctx.strokeStyle = "#111";
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
  },

  drawVotes(ctx, count) {
    for (let i = 0; i < count; i++) {
      const vx = -30 + i * 22;
      const vy = -110;
      ctx.fillStyle = "#ffd447";
      ctx.beginPath();
      ctx.arc(vx, vy, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#111";
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = "#000";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
