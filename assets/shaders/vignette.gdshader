shader_type canvas_item;
// Darkens the screen's edges and corners, drawn over everything on a full-screen ColorRect.

uniform vec4 tint : source_color = vec4(0.02, 0.016, 0.014, 1.0);
uniform float strength = 0.6;  // How dark the corners get.
uniform float inner = 0.32;    // Where the darkening starts, from the centre.

void fragment() {
	vec2 centred = (UV - 0.5) * vec2(1.0, 0.72);
	float edge = smoothstep(inner, 0.78, length(centred) * 1.35);
	COLOR = vec4(tint.rgb, edge * strength);
}
