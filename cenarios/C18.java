import java.util.List;

public class C18 {
    interface Trecho {
        int largura();
        String desenhar();
    }
    static final class Texto implements Trecho {
        private final String valor;
        Texto(String valor) {
            this.valor = valor;
        }
        public int largura() {
            return valor.length();
        }
        public String desenhar() {
            return valor;
        }
    }
    static final class Numero implements Trecho {
        private final int valor;
        Numero(int valor) {
            this.valor = valor;
        }
        public int largura() {
            return Integer.toString(valor).length();
        }
        public String desenhar() {
            return Integer.toString(valor);
        }
    }
    static final class Celula {
        private final Trecho trecho;
        private final int margem;
        private final boolean borda;
        Celula(Trecho trecho, int margem, boolean borda) {
            if (margem < 0) throw new IllegalArgumentException();
            this.trecho = trecho;
            this.margem = margem;
            this.borda = borda;
        }
        int largura() {
            return trecho.largura() + margem * 2 + (borda ? 2 : 0);
        }
        String desenhar() {
            String espacos = " ".repeat(margem);
            String resultado = espacos + trecho.desenhar() + espacos;
            return borda ? "|" + resultado + "|" : resultado;
        }
    }
    public static void main(String[] args) {
        List<Celula> celulas = List.of(new Celula(new Texto("Total"), 1, true),
                new Celula(new Numero(42), 2, false));
        for (Celula celula : celulas) {
            System.out.println(celula.desenhar());
            System.out.println("Largura: " + celula.largura());
        }
    }
}
