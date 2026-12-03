import java.util.ArrayList;
import java.util.List;

public class C10 {
    interface Bloco {
        void posicionar(int y);
        String descrever();
    }
    static final class BlocoFoto implements Bloco {
        private final String arquivo;
        private int y;
        BlocoFoto(String arquivo) {
            this.arquivo = arquivo;
        }
        public void posicionar(int y) {
            this.y = y;
        }
        public String descrever() {
            return "Foto " + arquivo + " em " + y;
        }
    }
    static final class BlocoLegenda implements Bloco {
        private final String texto;
        private int y;
        BlocoLegenda(String texto) {
            this.texto = texto;
        }
        public void posicionar(int y) {
            this.y = y;
        }
        public String descrever() {
            return "Legenda " + texto + " em " + y;
        }
    }
    static class Pagina {
        final List<String> montar(List<String> entradas) {
            List<String> resultado = new ArrayList<>();
            int y = 0;
            for (String entrada : entradas) {
                Bloco bloco = new BlocoLegenda(entrada);
                if (this instanceof PaginaFotos) bloco = new BlocoFoto(entrada);
                bloco.posicionar(y);
                resultado.add(bloco.descrever());
                y += 20;
            }
            return resultado;
        }
    }
    static final class PaginaFotos extends Pagina { }
    public static void main(String[] args) {
        Pagina texto = new Pagina();
        Pagina fotos = new PaginaFotos();
        System.out.println(texto.montar(List.of("Primeiro dia", "Formatura")));
        System.out.println(fotos.montar(List.of("a.png", "b.png")));
    }
}
