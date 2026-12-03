import java.util.ArrayList;
import java.util.List;

public class C22 {
    static final class Visita {
        final String nome;
        final int quantidade;
        Visita(String nome, int quantidade) {
            if (nome == null || nome.isBlank() || quantidade < 0) {
                throw new IllegalArgumentException("Dados inválidos");
            }
            this.nome = nome;
            this.quantidade = quantidade;
        }
        String descrever() {
            return nome + ": " + quantidade;
        }
    }

    static final class Agenda {
        private final List<Visita> entradas = new ArrayList<>();
        void adicionar(Visita entrada) {
            if (entrada == null) throw new IllegalArgumentException("Ausente");
            entradas.add(entrada);
        }
        int total() {
            int soma = 0;
            for (Visita entrada : entradas) soma += entrada.quantidade;
            return soma;
        }
        int quantidadeDeEntradas() {
            return entradas.size();
        }
        String relatorio() {
            StringBuilder texto = new StringBuilder("visitas\n");
            for (Visita entrada : entradas) {
                texto.append(entrada.descrever()).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Agenda relatorio = new Agenda();
        relatorio.adicionar(new Visita("A", 2));
        relatorio.adicionar(new Visita("B", 3));
        System.out.println(relatorio.relatorio());
        System.out.println(relatorio.quantidadeDeEntradas());
    }
}
