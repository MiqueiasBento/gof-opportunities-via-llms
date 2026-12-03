import java.util.ArrayList;
import java.util.List;

public class C07 {
    static final class Paragrafo {
        private final int largura;
        Paragrafo(int largura) {
            if (largura < 1) throw new IllegalArgumentException();
            this.largura = largura;
        }
        List<String> distribuir(String texto, String modo) {
            String[] palavras = texto.trim().split(" +");
            for (String palavra : palavras) {
                if (palavra.length() > largura) throw new IllegalArgumentException("Palavra longa");
            }
            List<String> linhas = new ArrayList<>();
            if (modo.equals("COMPACTO")) {
                String linha = "";
                for (String palavra : palavras) {
                    if (!linha.isEmpty() && linha.length() + 1 + palavra.length() > largura) {
                        linhas.add(linha);
                        linha = "";
                    }
                    linha += (linha.isEmpty() ? "" : " ") + palavra;
                }
                linhas.add(linha);
            } else if (modo.equals("LEITURA")) {
                List<String> grupo = new ArrayList<>();
                for (String palavra : palavras) {
                    String candidato = String.join(" ", grupo);
                    if (!grupo.isEmpty() && (grupo.size() == 3
                            || candidato.length() + 1 + palavra.length() > largura)) {
                        linhas.add(candidato);
                        grupo.clear();
                    }
                    grupo.add(palavra);
                }
                if (!grupo.isEmpty()) linhas.add(String.join(" ", grupo));
            } else {
                throw new IllegalArgumentException("Modo desconhecido");
            }
            return linhas;
        }
    }
    public static void main(String[] args) {
        Paragrafo paragrafo = new Paragrafo(24);
        String texto = "A biblioteca abre cedo e recebe novos leitores";
        System.out.println(paragrafo.distribuir(texto, "COMPACTO"));
        System.out.println(paragrafo.distribuir(texto, "LEITURA"));
    }
}
