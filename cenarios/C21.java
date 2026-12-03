import java.util.ArrayList;
import java.util.List;

public class C21 {
    static final class Inscricao {
        final String nome;
        final int quantidade;
        Inscricao(String nome, int quantidade) {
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

    static final class Lista {
        private final List<Inscricao> entradas = new ArrayList<>();
        void adicionar(Inscricao entrada) {
            if (entrada == null) throw new IllegalArgumentException("Ausente");
            entradas.add(entrada);
        }
        int total() {
            int soma = 0;
            for (Inscricao entrada : entradas) soma += entrada.quantidade;
            return soma;
        }
        int quantidadeDeEntradas() {
            return entradas.size();
        }
        String relatorio() {
            StringBuilder texto = new StringBuilder("inscrições\n");
            for (Inscricao entrada : entradas) {
                texto.append(entrada.descrever()).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Lista relatorio = new Lista();
        relatorio.adicionar(new Inscricao("A", 2));
        relatorio.adicionar(new Inscricao("B", 3));
        System.out.println(relatorio.relatorio());
        System.out.println(relatorio.quantidadeDeEntradas());
    }
}
