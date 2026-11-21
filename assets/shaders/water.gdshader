shader_type canvas_item;
// Shallow water seen from the side: a bright surface line that moves gently, a dark body that
// deepens downward, and slow glints of light just under the surface. Drawn over Rey's legs.

uniform vec4 surface_color : source_color = vec4(0.86, 0.7, 0.46, 1.0);
uniform vec4 shallow_color : source_color = vec4(0.13, 0.14, 0.13, 0.72);
uniform vec4 deep_color : source_color = vec4(0.05, 0.06, 0.06, 0.92);
uniform float surface_y = 0.0;  // The surface's height in the node's own pixels.
uniform float deep_px = 160.0;  // How far down it takes to get fully dark.
uniform float wave_px = 2.5;    // How high the surface line moves.

varying vec2 local_position;

void vertex() {
	local_position = VERTEX;
}

void fragment() {
	float x = local_position.x;
	float wave = wave_px * (sin(x * 0.035 + TIME * 1.1) * 0.6 + sin(x * 0.09 - TIME * 1.7) * 0.4);
	float depth = local_position.y - (surface_y + wave);
	if (depth < -2.0) {
		discard;
	}
	vec4 color = mix(shallow_color, deep_color, clamp(depth / deep_px, 0.0, 1.0));
	float ripple = sin(x * 0.05 + TIME * 0.8 + depth * 0.25) * sin(x * 0.021 - TIME * 0.5);
	float glints = smoothstep(0.55, 0.95, ripple) * (1.0 - smoothstep(4.0, 60.0, depth));
	float line = 1.0 - smoothstep(0.0, 2.5, abs(depth));
	color.rgb = mix(color.rgb, surface_color.rgb, clamp(glints * 0.45 + line, 0.0, 1.0));
	color.a = max(color.a, line * surface_color.a);
	COLOR = color;
}
