package com.example.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.server.IntegratedServer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.File;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;

/**
 * The film mod. It opens the world "film" by itself, then waits for film/job.json:
 * a list of frames, each with commands to run, a camera pose and a picture to save.
 * Nobody plays: the camera is set by the job, frame by frame.
 */
public class ExampleModClient implements ClientModInitializer {
	static final Logger LOG = LoggerFactory.getLogger("film");
	JsonArray frames;
	File outDir;
	File jobFile;
	int index, wait, ticks, menuTicks;
	String phase = "idle";
	boolean opened, hasCam, hudHidden;
	volatile boolean shotBusy;
	volatile String shotError;
	double cx, cy, cz;
	float cyaw, cpitch;

	@Override
	public void onInitializeClient() {
		ClientTickEvents.END_CLIENT_TICK.register(this::tick);
	}

	void tick(Minecraft mc) {
		try {
			step(mc);
		} catch (Exception e) {
			LOG.error("film: stopped", e);
			status(mc, "error: " + e);
			frames = null;
			phase = "idle";
		}
	}

	File dir(Minecraft mc) {
		File d = new File(mc.gameDirectory, "film");
		d.mkdirs();
		return d;
	}

	void status(Minecraft mc, String s) {
		try {
			Files.writeString(new File(dir(mc), "status.txt").toPath(), s, StandardCharsets.UTF_8);
		} catch (Exception ignored) {
		}
	}

	void step(Minecraft mc) throws Exception {
		mc.options.pauseOnLostFocus = false;
		if (mc.level == null || mc.player == null) {
			menuTicks++;
			if (!opened && menuTicks > 100 && new File(mc.gameDirectory, "saves/film").isDirectory()) {
				opened = true;
				status(mc, "opening the world");
				mc.createWorldOpenFlows().openWorld("film", () -> {});
			}
			return;
		}
		if (!hudHidden) {
			Field f = mc.gui.hud.getClass().getDeclaredField("isHidden");
			f.setAccessible(true);
			f.setBoolean(mc.gui.hud, true);
			hudHidden = true;
			status(mc, "ready");
		}
		if (hasCam) pose(mc);
		ticks++;
		switch (phase) {
			case "idle" -> {
				if (ticks % 10 != 0) return;
				File j = new File(dir(mc), "job.json");
				if (!j.isFile()) return;
				JsonObject job = JsonParser.parseString(Files.readString(j.toPath(), StandardCharsets.UTF_8)).getAsJsonObject();
				jobFile = j;
				frames = job.getAsJsonArray("frames");
				outDir = new File(job.get("out").getAsString());
				outDir.mkdirs();
				if (job.has("size")) {
					JsonArray s = job.getAsJsonArray("size");
					mc.getWindow().setWindowed(s.get(0).getAsInt(), s.get(1).getAsInt());
				}
				index = 0;
				phase = "next";
			}
			case "next" -> {
				if (index >= frames.size()) {
					Files.move(jobFile.toPath(), new File(dir(mc), "job.done.json").toPath(), StandardCopyOption.REPLACE_EXISTING);
					status(mc, "done " + frames.size());
					frames = null;
					phase = "idle";
					return;
				}
				JsonObject f = frames.get(index).getAsJsonObject();
				IntegratedServer server = mc.getSingleplayerServer();
				if (f.has("cmd") && server != null) {
					for (JsonElement c : f.getAsJsonArray("cmd")) {
						String text = c.getAsString();
						server.execute(() -> server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), text));
					}
				}
				if (f.has("cam")) {
					JsonArray a = f.getAsJsonArray("cam");
					cx = a.get(0).getAsDouble();
					cy = a.get(1).getAsDouble();
					cz = a.get(2).getAsDouble();
					cyaw = a.get(3).getAsFloat();
					cpitch = a.get(4).getAsFloat();
					hasCam = true;
					pose(mc);
				}
				if (f.has("fov")) mc.options.fov().set(f.get("fov").getAsInt());
				wait = f.has("settle") ? f.get("settle").getAsInt() : 3;
				phase = "wait";
			}
			case "wait" -> {
				if (--wait > 0) return;
				JsonObject f = frames.get(index).getAsJsonObject();
				if (!f.has("file")) {
					index++;
					phase = "next";
					return;
				}
				File out = new File(outDir, f.get("file").getAsString());
				shotBusy = true;
				shotError = null;
				Screenshot.takeScreenshot(mc.gameRenderer.mainRenderTarget(), img -> {
					try {
						img.writeToFile(out);
					} catch (Exception e) {
						shotError = e.toString();
					} finally {
						img.close();
						shotBusy = false;
					}
				});
				phase = "shot";
			}
			case "shot" -> {
				if (shotBusy) return;
				if (shotError != null) throw new RuntimeException(shotError);
				index++;
				if (index % 10 == 0) status(mc, "frame " + index + " of " + frames.size());
				phase = "next";
			}
			default -> phase = "idle";
		}
	}

	void pose(Minecraft mc) {
		mc.player.snapTo(cx, cy, cz, cyaw, cpitch);
		mc.player.setYHeadRot(cyaw);
		mc.player.setOldPosAndRot();
		mc.player.setDeltaMovement(0, 0, 0);
	}
}
