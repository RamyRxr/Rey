shader_type canvas_item;
render_mode unshaded;
// A wall of flames standing on the bottom edge of its sprite: tongues of moving noise climb it, bright
// at the foot, breaking up and dying out towards the top and the sides. (KoboArena's walls.)

uniform vec4 core_color : source_color = vec4(1.0, 0.78, 0.36, 1.0);
uniform vec4 flame_color : source_color = vec4(0.9, 0.3, 0.07, 1.0);
uniform vec4 edge_color : source_color = vec4(0.5, 0.07, 0.03, 1.0);
uniform vec2 size_px = vec2(360.0, 760.0);   // The sprite's size, so the tongues keep their shape.
uniform vec2 tongue_px = vec2(52.0, 150.0);  // How wide and tall a tongue is.
uniform float rise = 1.5;                    // How fast they climb (tongues a second).
uniform float brightness = 1.25;   // Over 1 it glows (HDR).
uniform float seed = 0.0;                    // Two walls don't burn alike.

float hash(vec2 cell) {
	vec3 p = fract(vec3(cell.xyx) * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise(vec2 at) {
	vec2 cell = floor(at);
	vec2 f = fract(at);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(cell), hash(cell + vec2(1.0, 0.0)), f.x),
			mix(hash(cell + vec2(0.0, 1.0)), hash(cell + vec2(1.0, 1.0)), f.x), f.y);
}

float tongues(vec2 at) {
	return noise(at) * 0.55 + noise(at * 2.1 + 17.0) * 0.3 + noise(at * 4.3 + 41.0) * 0.15;
}

void fragment() {
	float height = 1.0 - UV.y;
	float time = TIME * rise;
	vec2 at = UV * size_px / tongue_px + vec2(seed, time);
	at.x += (noise(vec2(UV.y * 5.0 + time, seed)) - 0.5) * 1.6 * height;   // They lean and sway, more higher up.
	float side = abs(UV.x - 0.5) * 2.0;
	float reach = 1.0 - height * 0.95 - side * side * 0.75;   // How solid the fire is here.
	float heat = clamp(tongues(at) * 1.25 + reach - 0.85, 0.0, 1.0);
	heat *= smoothstep(1.0, 0.7, side) * smoothstep(1.0, 0.6, height);
	float foot = smoothstep(0.0, mix(0.02, 0.07, noise(vec2(UV.x * 14.0, time))), height);   // Gone by the floor, unevenly: no straight cut.
	vec3 color = mix(edge_color.rgb, flame_color.rgb, smoothstep(0.08, 0.38, heat));
	color = mix(color, core_color.rgb, smoothstep(0.42, 0.85, heat));
	COLOR = vec4(color * brightness, smoothstep(0.02, 0.4, heat) * foot * COLOR.a);
}
