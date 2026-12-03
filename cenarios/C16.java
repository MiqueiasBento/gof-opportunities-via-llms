import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class C16 {
    interface Repositorio {
        String buscar(String chave);
    }
    static final class Memoria implements Repositorio {
        private int leituras;
        public String buscar(String chave) {
            leituras++;
            return "registro:" + chave;
        }
        int leituras() {
            return leituras;
        }
    }
    static final class Consulta {
        private final Repositorio dados;
        private final boolean cacheAtivo;
        private final boolean auditoriaAtiva;
        private final Map<String, String> cache = new HashMap<>();
        private final List<String> eventos = new ArrayList<>();
        Consulta(Repositorio dados, boolean cacheAtivo, boolean auditoriaAtiva) {
            this.dados = dados;
            this.cacheAtivo = cacheAtivo;
            this.auditoriaAtiva = auditoriaAtiva;
        }
        String buscar(String chave) {
            if (chave.isBlank()) throw new IllegalArgumentException();
            if (auditoriaAtiva) eventos.add("Consulta: " + chave);
            if (cacheAtivo && cache.containsKey(chave)) return cache.get(chave);
            String valor = dados.buscar(chave);
            if (cacheAtivo) cache.put(chave, valor);
            return valor;
        }
        int eventos() {
            return eventos.size();
        }
    }
    public static void main(String[] args) {
        Memoria memoria = new Memoria();
        Consulta consulta = new Consulta(memoria, true, true);
        System.out.println(consulta.buscar("A"));
        System.out.println(consulta.buscar("A"));
        System.out.println("Leituras: " + memoria.leituras());
        System.out.println("Eventos: " + consulta.eventos());
    }
}
