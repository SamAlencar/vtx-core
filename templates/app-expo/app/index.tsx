import { SafeAreaView, StyleSheet } from "react-native";

import { CartaoExemplo } from "../src/componentes/CartaoExemplo";

export default function TelaInicial() {
  return (
    <SafeAreaView style={estilos.tela}>
      <CartaoExemplo />
    </SafeAreaView>
  );
}

const estilos = StyleSheet.create({
  tela: { flex: 1, justifyContent: "center" },
});
