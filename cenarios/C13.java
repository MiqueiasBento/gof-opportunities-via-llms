import java.util.ArrayList;
import java.util.List;

public class C13 {
    static final class Documento {
        private String titulo = "";
        private int versao;
        String titulo() {
            return titulo;
        }
        int versao() {
            return versao;
        }
        void renomear(String novo) {
            if (novo.equals(titulo)) return;
            titulo = novo;
            versao++;
        }
    }
    static final class Historico {
        private final Documento documento;
        private final List<String> alteracoes = new ArrayList<>();
        private int versaoVista;
        Historico(Documento documento) {
            this.documento = documento;
        }
        void verificar() {
            if (documento.versao() == versaoVista) return;
            versaoVista = documento.versao();
            alteracoes.add(documento.titulo());
        }
        int tamanho() {
            return alteracoes.size();
        }
    }
    static final class Contador {
        private final Documento documento;
        private int palavras;
        private int versaoVista;
        Contador(Documento documento) {
            this.documento = documento;
        }
        void verificar() {
            if (documento.versao() == versaoVista) return;
            versaoVista = documento.versao();
            String titulo = documento.titulo();
            palavras = titulo.isBlank() ? 0 : titulo.trim().split(" +").length;
        }
        int palavras() {
            return palavras;
        }
    }
    public static void main(String[] args) {
        Documento documento = new Documento();
        Historico historico = new Historico(documento);
        Contador contador = new Contador(documento);
        for (String titulo : List.of("Relatório", "Relatório do campus", "Relatório final")) {
            documento.renomear(titulo);
        }
        historico.verificar();
        contador.verificar();
        documento.renomear("");
        historico.verificar();
        contador.verificar();
        System.out.println("Versão: " + documento.versao());
        System.out.println("Histórico: " + historico.tamanho());
        System.out.println("Palavras: " + contador.palavras());
    }
}
