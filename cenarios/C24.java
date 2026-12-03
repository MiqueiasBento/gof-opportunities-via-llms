import java.util.ArrayList;
import java.util.List;

public class C24 {
    static final class Tarefa {
        final String nome;
        final int quantidade;
        Tarefa(String nome, int quantidade) {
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

    static final class Quadro {
        private final List<Tarefa> entradas = new ArrayList<>();
        void adicionar(Tarefa entrada) {
            if (entrada == null) throw new IllegalArgumentException("Ausente");
            entradas.add(entrada);
        }
        int total() {
            int soma = 0;
            for (Tarefa entrada : entradas) soma += entrada.quantidade;
            return soma;
        }
        int quantidadeDeEntradas() {
            return entradas.size();
        }
        String relatorio() {
            StringBuilder texto = new StringBuilder("tarefas\n");
            for (Tarefa entrada : entradas) {
                texto.append(entrada.descrever()).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Quadro relatorio = new Quadro();
        relatorio.adicionar(new Tarefa("A", 2));
        relatorio.adicionar(new Tarefa("B", 3));
        System.out.println(relatorio.relatorio());
        System.out.println(relatorio.quantidadeDeEntradas());
    }
}
