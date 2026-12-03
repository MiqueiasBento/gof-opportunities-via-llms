import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class C05 {
    static final class Candidato {
        final String nome;
        final int nota;
        final int renda;
        Candidato(String nome, int nota, int renda) {
            if (nota < 0 || renda < 0) throw new IllegalArgumentException();
            this.nome = nome;
            this.nota = nota;
            this.renda = renda;
        }
        public String toString() {
            return nome;
        }
    }

    static final class Selecao {
        List<Candidato> selecionar(List<Candidato> inscritos, String edital, int vagas) {
            if (vagas < 1) throw new IllegalArgumentException("Vagas inválidas");
            List<Candidato> classificados = new ArrayList<>(inscritos);
            if (edital.equals("MERITO")) {
                classificados.sort(Comparator.comparingInt((Candidato c) -> c.nota)
                        .reversed().thenComparing(c -> c.nome));
            } else if (edital.equals("SOCIAL")) {
                classificados.removeIf(c -> c.renda > 2000);
                classificados.sort(Comparator.comparingInt((Candidato c) -> c.renda)
                        .thenComparing(Comparator.comparingInt((Candidato c) -> c.nota).reversed())
                        .thenComparing(c -> c.nome));
            } else if (edital.equals("MISTO")) {
                classificados.removeIf(c -> c.nota < 60);
                classificados.sort(Comparator.comparingInt((Candidato c) ->
                        c.nota * 100 - c.renda / 10).reversed().thenComparing(c -> c.nome));
            } else {
                throw new IllegalArgumentException("Edital desconhecido");
            }
            return List.copyOf(classificados.subList(0, Math.min(vagas, classificados.size())));
        }
    }

    public static void main(String[] args) {
        List<Candidato> inscritos = List.of(new Candidato("Ana", 90, 3500),
                new Candidato("Bia", 80, 900), new Candidato("Caio", 70, 500));
        Selecao selecao = new Selecao();
        for (String edital : List.of("MERITO", "SOCIAL", "MISTO")) {
            System.out.println(edital + ": " + selecao.selecionar(inscritos, edital, 2));
        }
        System.out.println("Inscritos preservados: " + inscritos.size());
    }
}
