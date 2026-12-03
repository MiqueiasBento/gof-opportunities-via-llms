import java.util.ArrayList;
import java.util.List;

public class C13 {
    static final class Historico {
        private final List<String> alteracoes = new ArrayList<>();
        void salvar(String titulo) {
            alteracoes.add(titulo);
        }
        int tamanho() {
            return alteracoes.size();
        }
    }
    static final class Contador {
        private int palavras;
        void calcular(String titulo) {
            palavras = titulo.isBlank() ? 0 : titulo.trim().split(" +").length;
        }
        int palavras() {
            return palavras;
        }
    }
    static final class Documento {
        private String titulo = "";
        String titulo() {
            return titulo;
        }
        void renomear(String titulo) {
            this.titulo = titulo;
        }
    }
    static final class Editor {
        private final Documento documento;
        private final Historico historico;
        private final Contador contador;
        Editor(Documento documento, Historico historico, Contador contador) {
            this.documento = documento;
            this.historico = historico;
            this.contador = contador;
        }
        void digitar(String titulo) {
            documento.renomear(titulo);
            historico.salvar(documento.titulo());
            contador.calcular(documento.titulo());
        }
        void limpar() {
            documento.renomear("");
            historico.salvar(documento.titulo());
            contador.calcular(documento.titulo());
        }
    }
    public static void main(String[] args) {
        Historico historico = new Historico();
        Contador contador = new Contador();
        Editor editor = new Editor(new Documento(), historico, contador);
        editor.digitar("Relatório do campus");
        System.out.println(contador.palavras());
        editor.limpar();
        System.out.println(historico.tamanho());
    }
}
