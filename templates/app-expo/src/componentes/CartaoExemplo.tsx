import { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { proximoContador, saudacao } from "../exemplo";

const LIMITE = 5;

export function CartaoExemplo() {
  const [contador, setContador] = useState(0);
  return (
    <View style={estilos.cartao}>
      <Text style={estilos.titulo}>{saudacao("mundo")}</Text>
      <Text style={estilos.texto}>
        Tela sintética do template: troque pelo primeiro fluxo real do cliente.
      </Text>
      <Pressable
        accessibilityLabel="Avançar o contador de exemplo"
        accessibilityRole="button"
        onPress={() => setContador((atual) => proximoContador(atual, LIMITE))}
        style={estilos.botao}
      >
        <Text style={estilos.botaoTexto}>Toques: {contador}</Text>
      </Pressable>
    </View>
  );
}

const estilos = StyleSheet.create({
  cartao: { gap: 12, padding: 24 },
  titulo: { fontSize: 28, fontWeight: "700" },
  texto: { fontSize: 16, lineHeight: 24 },
  botao: {
    alignItems: "center",
    backgroundColor: "#1d4ed8",
    borderRadius: 8,
    minHeight: 48,
    justifyContent: "center",
    paddingHorizontal: 16,
  },
  botaoTexto: { color: "#ffffff", fontSize: 16, fontWeight: "600" },
});
