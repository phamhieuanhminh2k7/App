const G = [["#8cc6ea", "#dff0f7", "#7cc36a"], ["#fff3d6", "#ffe0a8", "#f0c070"], ["#22305c", "#4a5fa0", "#2b3a66"], ["#ffffff", "#f3f6fa", "#ffffff"]];
for (let i = 1; i <= TIMES.lines.length; i++) scene(from(i), to(i), g => { const [a, b, c] = G[i % 4]; g.fill([a, b]); g.ground(1300, c, { hill: 30, seed: i }); g.person({ x: 540, y: 1290, h: 800, shirt: "#e8604c", face: { mood: "calm" } }); });
