extends RefCounted
## Türkçe büyük/küçük harf. Godot'nun to_upper/to_lower/capitalize işlevleri i-İ ve ı-I çiftini bilmez;
## capitalize ayrıca "K2"yi "K 2" yapar.


static func upper(s: String) -> String:
	return s.replace("i", "İ").replace("ı", "I").to_upper()


static func lower(s: String) -> String:
	return s.replace("İ", "i").replace("I", "ı").to_lower()


## "BARIŞ'IN GÜNLÜĞÜ" -> "Barış'ın Günlüğü". Rakamlı kodlar (K2, SS-0417), tek harfler ve zaten küçük yazılmış sözcükler aynen kalır.
static func title(s: String) -> String:
	var out: Array = []
	for w in s.split(" "):
		out.append(_word(w))
	return " ".join(out)


static func _word(w: String) -> String:
	var first := -1
	var letters := 0
	for i in w.length():
		if w[i] >= "0" and w[i] <= "9":
			return w
		if upper(w[i]) != lower(w[i]):
			letters += 1
			if first < 0:
				first = i
	if letters < 2 or w != upper(w):
		return w
	if w == "VE":
		return "ve"
	return w.substr(0, first + 1) + lower(w.substr(first + 1))
